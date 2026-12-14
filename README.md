# cnki-refkit

A small, dependency-free toolkit for checking, cleaning and converting
GB/T 7714 reference lists — the format Chinese universities require, and
the format CNKI produces with its "GB/T 7714 citation export".

Chinese graduate and undergraduate students assemble reference lists from
database exports by hand, and the common failures are mechanical:
duplicated entries, numbering gaps, journal articles missing page ranges
or volume/issue, leftover placeholder text, and DOIs that a school
template does not want. cnki-refkit catches those before submission.

**Scope, honestly stated:** the tool works on reference text you have
already exported yourself. It does not scrape CNKI or any other database,
and a format check cannot prove a cited work exists — that still has to
be verified against the source record. What it removes is the mechanical
error layer on top of that verification.

## Features

- `refkit check` — report duplicate titles/DOIs, numbering gaps and
  duplicates, missing year, journal articles without pages, volume or
  journal name, theses without an institution, placeholder text
  (`XX`, `____`, `TODO`), and optionally entries containing a DOI.
- `refkit clean` — renumber from `[1]` and strip DOIs, producing a list
  ready to paste into a thesis.
- `refkit bibtex` — convert entries to BibTeX for Zotero/LaTeX workflows.
- Pure Python standard library, Python 3.9+. Usable as a library too.

## Quick start

```bash
git clone https://github.com/bainm1356-sys/cnki-refkit.git
cd cnki-refkit
pip install -e .

refkit check examples/sample_refs.txt
refkit check --warn-doi my_refs.txt
refkit clean my_refs.txt > cleaned_refs.txt
refkit bibtex my_refs.txt > refs.bib
```

The sample file is fictional and deliberately contains a duplicate, a
numbering gap and a missing page range, so `check` has something to find:

```text
4 entries checked, 3 issue(s) found.
[4] error: numbering gap: entry missing
[3] error: duplicate title, first seen at [1]
[5] warning: journal article without page range
```

## Library use

```python
from refkit import parse_text, validate, clean_list

refs = parse_text(open("my_refs.txt", encoding="utf-8").read())
for issue in validate(refs, warn_doi=True):
    print(issue)
print(clean_list(refs))
```

## Roadmap

- Read `.docx` reference sections directly
- Optional Crossref lookup to flag DOIs that resolve to a different title
- GB/T 7714-2025 field rules (accessed dates for online sources, etc.)
- A simple web UI for students who do not use a terminal

## Contributing

Issues and pull requests are welcome — especially real-world export
samples (with titles anonymised if you prefer) that the parser mishandles.
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).

---

# 中文说明

cnki-refkit 是一个零依赖小工具，处理知网「GB/T 7714 格式引文」导出
的参考文献列表：

- `refkit check`：查重复题名/DOI、编号断号与重号、缺年份、期刊论文
  缺页码/卷期/刊名、学位论文缺授予单位、残留占位符（XX、____），
  可选提示带 DOI 的条目；
- `refkit clean`：重新编号并去掉 DOI，输出可直接粘进论文的清单；
- `refkit bibtex`：转成 BibTeX，配合 Zotero / LaTeX 使用。

它只处理你自己从数据库导出的文本，不爬取知网，也不证明文献真实
存在——真实性仍需对照原文核实。它解决的是核实之上的机械错误层：
抄错、漏项、重复、断号。
