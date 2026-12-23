# AGENTS.md

pytidal harvests TIDAL albums, tracks and artists from their public pages.

| Path | Content |
| :--- | :--- |
| `pytidal/harvest/_page.py` | One page request, Open Graph text, the step loop |
| `pytidal/harvest/tidal_*.py` | The three harvestkit sources |
| `tests/` | Tests |

Setup and tests:

```bash
uv venv
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest -m "not live"
```

Rules:

- A failed request never counts as an id without an entry.
- Tests and examples use made-up pages.
- Never edit `pytidal/version.py`.
