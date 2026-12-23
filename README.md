# pytidal
<!-- agent-hint
covers: what the package does, install, one example, links
source: pytidal/harvest/__init__.py, pytidal/harvest/_page.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pytidal collects albums, tracks and artists of [TIDAL](https://tidal.com/) into JSONL files. It reads the public page of one id after another. It needs no account, key or token.

## Install

Python 3.11 or later. Install from the repository: the name `pytidal` on PyPI belongs to another project.

```bash
git clone https://github.com/LeMetadatarr/pytidal
cd pytidal
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

The extra `hf` installs the Hugging Face publisher. The extra `stealth` installs `unblock_requests`, which the harvest then uses: `uv pip install --prerelease=allow ".[hf,stealth]"`.

## Example

This example sends nothing to TIDAL. A source of its own answers with made-up pages: id 1 is an album, and id 2 has no entry.

```python
import json
from pathlib import Path

import requests
from pytidal.harvest.tidal_albums import TidalAlbumsSource


class MadeUpSite:
    def get(self, url, **kwargs):
        title = "Band - Record" if url.endswith("/1") else "TIDAL"
        reply = requests.Response()
        reply.status_code, reply.url = 200, url
        reply._content = (f'<meta property="og:title" content="{title}">'
                          '<meta property="og:description" content="Listen to Record on TIDAL">').encode()
        return reply


class MadeUpAlbums(TidalAlbumsSource):
    def session(self):
        return MadeUpSite()


source = MadeUpAlbums(delay=0)
source.start, source.end = 1, 2
print(source.run(Path("out")))
row = json.loads(Path("out/tidal_albums.jsonl").read_text())
print(row["tidal_id"], row["artist"], "/", row["name"])
```

```text
1
1 Band / Record
```

## Documentation

| Page | Content |
| :--- | :--- |
| [Index](docs/index.md) | The reading order |
| [Harvest](docs/harvest.md) | The command, its options, stops and resume |
| [Dataset](docs/dataset.md) | The fields of the rows |

## Terms

You are responsible for the terms of TIDAL, also when you publish a file.

## Licence

Apache-2.0.
