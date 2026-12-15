"""Core parsing and validation for GB/T 7714 reference lists.

The tool works on reference text the user has already exported from a
database (for example a CNKI "GB/T 7714 format citation" export). It
checks format and internal consistency only; it does not scrape any
database and cannot prove that a cited work exists. Existence still has
to be verified against the source record.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_NUMBER_RE = re.compile(r"^\s*\[(\d+)\]\s*")
_TYPE_RE = re.compile(r"\[([A-Z]+(?:/[A-Z]+)?)\]")
_YEAR_RE = re.compile(r"(19|20)\d{2}")
_DOI_RE = re.compile(r"10\.\d{4,9}/[^\s,;，。]+")
_PAGES_RE = re.compile(r"[:：]\s*(\d+)\s*[-–—~]\s*(\d+)")
_VOLUME_ISSUE_RE = re.compile(r"(\d+)\s*\(\s*([0-9][0-9A-Za-z_]*)\s*\)")
_ISSUE_ONLY_RE = re.compile(r"^\s*\(\s*([0-9][0-9A-Za-z_]*)\s*\)")
_EMPTY_PAGES_RE = re.compile(r"[:：]\s*(?:\.|。|DOI\s*[:：])", re.IGNORECASE)
# Export artefact: initials first and a one-letter "surname", e.g. "A. A M ,A. S L"
_GARBLED_AUTHOR_RE = re.compile(r"(?:^|\[\d+\]|,)\s*(?:[A-Z]\.\s*)(?:[A-Z]\s+)?[A-Z]\s*(?:,|\s*\.)")
_PLACEHOLDER_RE = re.compile(r"(XX+|____|待填|TODO)", re.IGNORECASE)


@dataclass
class Reference:
    raw: str
    number: int | None = None
    authors: str = ""
    title: str = ""
    type_code: str = ""
    source: str = ""
    year: str = ""
    volume: str = ""
    issue: str = ""
    pages: str = ""
    doi: str = ""


@dataclass
class Issue:
    level: str  # "error" or "warning"
    number: int | None
    message: str

    def __str__(self) -> str:
        label = f"[{self.number}]" if self.number is not None else "[?]"
        return f"{label} {self.level}: {self.message}"


def parse_entry(text: str) -> Reference:
    raw = " ".join(text.strip().split())
    ref = Reference(raw=raw)

    body = raw
    m = _NUMBER_RE.match(body)
    if m:
        ref.number = int(m.group(1))
        body = body[m.end():]

    doi = _DOI_RE.search(body)
    if doi:
        ref.doi = doi.group(0).rstrip(".")

    type_match = _TYPE_RE.search(body)
    if type_match:
        ref.type_code = type_match.group(1)
        head = body[: type_match.start()]
        tail = body[type_match.end():].lstrip(".。 ")
    else:
        head = body
        tail = ""

    # Authors end at the first ". " (or Chinese full stop) before the title.
    split = re.split(r"\.\s+|。\s*", head, maxsplit=1)
    if len(split) == 2:
        ref.authors, ref.title = split[0].strip(), split[1].strip()
    else:
        ref.title = head.strip()

    year = _YEAR_RE.search(tail)
    if year:
        ref.year = year.group(0)
        ref.source = tail[: year.start()].strip(" ,，.。")
        after_year = tail[year.end():]
        vi = _VOLUME_ISSUE_RE.search(after_year)
        if vi:
            ref.volume, ref.issue = vi.group(1), vi.group(2)
        else:
            # Chinese journals often cite year(issue):pages with no volume.
            io = _ISSUE_ONLY_RE.match(after_year)
            if io:
                ref.issue = io.group(1)
    else:
        ref.source = tail.strip(" ,，.。")

    pages = _PAGES_RE.search(tail)
    if pages:
        ref.pages = f"{pages.group(1)}-{pages.group(2)}"

    return ref


def parse_text(text: str) -> list[Reference]:
    """Split a reference list into entries.

    Entries may be numbered (``[1] ...``) and may wrap across lines.
    Unnumbered input is treated as one entry per non-empty line.
    """
    entries: list[str] = []
    current: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if _NUMBER_RE.match(stripped):
            if current is not None:
                entries.append(current)
            current = stripped
        elif current is not None and entries_or_numbered(text):
            current = f"{current} {stripped}"
        else:
            if current is not None:
                entries.append(current)
            current = stripped
    if current is not None:
        entries.append(current)
    return [parse_entry(e) for e in entries]


def entries_or_numbered(text: str) -> bool:
    return bool(re.search(r"^\s*\[\d+\]", text, re.MULTILINE))


def _norm_title(title: str) -> str:
    return re.sub(r"[\s\W_]+", "", title, flags=re.UNICODE).lower()


def validate(refs: list[Reference], warn_doi: bool = False) -> list[Issue]:
    issues: list[Issue] = []

    numbers = [r.number for r in refs if r.number is not None]
    if numbers:
        seen: set[int] = set()
        for n in numbers:
            if n in seen:
                issues.append(Issue("error", n, "duplicate entry number"))
            seen.add(n)
        expected = set(range(1, max(numbers) + 1))
        for missing in sorted(expected - seen):
            issues.append(Issue("error", missing, "numbering gap: entry missing"))

    titles: dict[str, int | None] = {}
    dois: dict[str, int | None] = {}
    for ref in refs:
        n = ref.number
        if _PLACEHOLDER_RE.search(ref.raw):
            issues.append(Issue("error", n, "contains placeholder text (XX / ____ / TODO)"))
        if not ref.type_code:
            issues.append(Issue("warning", n, "missing document type code such as [J], [M] or [D]"))
        if not ref.year:
            issues.append(Issue("error", n, "missing publication year"))
        if _GARBLED_AUTHOR_RE.search(ref.raw):
            issues.append(Issue("warning", n, "author names look garbled (initials before a one-letter surname); check the export"))
        if ref.type_code == "J":
            if _EMPTY_PAGES_RE.search(ref.raw):
                issues.append(Issue("error", n, "empty page field after the colon"))
            elif not ref.pages:
                issues.append(Issue("warning", n, "journal article without page range"))
            if not ref.volume and not ref.issue:
                issues.append(Issue("warning", n, "journal article without volume or issue"))
            if not ref.source:
                issues.append(Issue("error", n, "journal article without journal name"))
        if ref.type_code == "D" and not ref.source:
            issues.append(Issue("warning", n, "thesis without degree-granting institution"))
        if warn_doi and ref.doi:
            issues.append(Issue("warning", n, f"contains DOI ({ref.doi})"))

        key = _norm_title(ref.title)
        if key:
            if key in titles:
                issues.append(
                    Issue("error", n, f"duplicate title, first seen at [{titles[key]}]")
                )
            else:
                titles[key] = n
        if ref.doi:
            if ref.doi in dois:
                issues.append(
                    Issue("error", n, f"duplicate DOI, first seen at [{dois[ref.doi]}]")
                )
            else:
                dois[ref.doi] = n
    return issues


def clean_entry(ref: Reference, strip_doi: bool = True) -> str:
    text = _NUMBER_RE.sub("", ref.raw).strip()
    if strip_doi and ref.doi:
        text = re.sub(r"[\s.。]*DOI\s*[:：]?\s*" + re.escape(ref.doi) + r"\.?", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s+" + re.escape(ref.doi) + r"\.?", "", text)
    text = " ".join(text.split()).strip()
    if text and not text.endswith((".", "。")):
        text += "."
    return text


def clean_list(refs: list[Reference], strip_doi: bool = True) -> str:
    lines = [
        f"[{i}] {clean_entry(ref, strip_doi=strip_doi)}"
        for i, ref in enumerate(refs, start=1)
    ]
    return "\n".join(lines) + ("\n" if lines else "")


_BIBTEX_TYPES = {
    "J": "article",
    "M": "book",
    "D": "phdthesis",
    "C": "inproceedings",
    "N": "misc",
    "EB/OL": "misc",
    "S": "misc",
    "P": "misc",
    "R": "techreport",
}


def to_bibtex(refs: list[Reference]) -> str:
    chunks: list[str] = []
    for i, ref in enumerate(refs, start=1):
        entry_type = _BIBTEX_TYPES.get(ref.type_code, "misc")
        fields: list[tuple[str, str]] = []
        if ref.authors:
            fields.append(("author", ref.authors.replace(", ", " and ").replace("，", " and ")))
        if ref.title:
            fields.append(("title", ref.title))
        if ref.source:
            key = "journal" if entry_type == "article" else "publisher" if entry_type == "book" else "school" if entry_type == "phdthesis" else "howpublished"
            fields.append((key, ref.source))
        if ref.year:
            fields.append(("year", ref.year))
        if ref.volume:
            fields.append(("volume", ref.volume))
        if ref.issue:
            fields.append(("number", ref.issue))
        if ref.pages:
            fields.append(("pages", ref.pages.replace("-", "--")))
        if ref.doi:
            fields.append(("doi", ref.doi))
        body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields)
        chunks.append(f"@{entry_type}{{ref{i},\n{body}\n}}")
    return "\n\n".join(chunks) + ("\n" if chunks else "")
