# Changelog

## Unreleased

- `check`: no longer warns about a missing volume for the common
  Chinese-journal `year(issue):pages` form; supplement issues such as
  `6(6_suppl3)` are parsed; an empty page field (`6(6_suppl3):.`) is an
  error; author names garbled by an export (initials before a one-letter
  surname, e.g. `A. A M`) are flagged.

## 0.1.0 - 2026-12-14

- Initial release.
- Parse numbered GB/T 7714 reference lists, including wrapped lines.
- `check`: duplicates, numbering gaps, missing year/pages/volume/source,
  placeholder text, optional DOI warnings.
- `clean`: renumber and strip DOIs.
- `bibtex`: convert to BibTeX.
