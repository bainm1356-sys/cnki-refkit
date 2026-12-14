"""Command line interface: refkit check / clean / bibtex."""

from __future__ import annotations

import argparse
import sys

from .core import clean_list, parse_text, to_bibtex, validate


def _read(path: str | None) -> str:
    if path and path != "-":
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    return sys.stdin.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="refkit",
        description="Check, clean and convert GB/T 7714 reference lists "
        "(for example CNKI citation exports).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="report format and consistency problems")
    p_check.add_argument("file", nargs="?", help="reference list text file (default: stdin)")
    p_check.add_argument("--warn-doi", action="store_true", help="warn about entries containing a DOI")

    p_clean = sub.add_parser("clean", help="renumber entries and strip DOIs")
    p_clean.add_argument("file", nargs="?", help="reference list text file (default: stdin)")
    p_clean.add_argument("--keep-doi", action="store_true", help="keep DOIs instead of stripping them")

    p_bib = sub.add_parser("bibtex", help="convert entries to BibTeX")
    p_bib.add_argument("file", nargs="?", help="reference list text file (default: stdin)")

    args = parser.parse_args(argv)
    refs = parse_text(_read(args.file))

    if args.command == "check":
        issues = validate(refs, warn_doi=args.warn_doi)
        print(f"{len(refs)} entries checked, {len(issues)} issue(s) found.")
        for issue in issues:
            print(issue)
        return 1 if any(i.level == "error" for i in issues) else 0
    if args.command == "clean":
        sys.stdout.write(clean_list(refs, strip_doi=not args.keep_doi))
        return 0
    if args.command == "bibtex":
        sys.stdout.write(to_bibtex(refs))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
