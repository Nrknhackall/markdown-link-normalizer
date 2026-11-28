# Markdown Link Normalizer

A small offline CLI that normalizes local paths in Markdown inline links and images. It changes backslashes to forward slashes and removes redundant `.` path segments while preserving labels, external URLs, query strings, fragments, inline code, and fenced code.

## Requirements

- Python 3.11 or later
- No dependencies or network access

## Usage

```powershell
py markdown_link_normalizer.py README.md
Get-Content README.md -Raw | py markdown_link_normalizer.py -
```

Output goes to standard output; redirect it to a file to save a normalized copy. The source file is never modified. Only inline links and images with a destination on the same line are handled. Reference links, HTML, and complex nested-parenthesis destinations are left outside the supported syntax.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```
