# Contributing

Thanks for helping improve cnki-refkit.

## Reporting a parsing problem

Open an issue with the smallest reference entry that is parsed or checked
incorrectly. Anonymising author names and titles is fine, but keep the
punctuation and field order exactly as exported — that is what the parser
depends on.

## Development

```bash
pip install -e .
python -m unittest discover -s tests -v
```

Please add a test for any parsing or validation change. The project uses
only the Python standard library; keep it that way unless there is a
strong reason not to.
