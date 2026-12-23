"""Tidal album metadata scraper — migrated onto the engine.

Scans tidal.com/album/{id} pages sequentially and extracts metadata from
Open Graph tags. No API key or account required.

The Tidal album ID space is dense in the low millions; IDs that don't map
to albums return the generic TIDAL page title and are skipped.

Schema per row:
  tidal_id, title, artist, name, description, image_url, url

The cursor is the next Tidal ID to scan (mirrors the original's ``next_id``
checkpoint field). ``id_field=""``: sequential IDs are scanned once per run
and never revisited, so no dedup field is needed (matching ``tidal_artists``).

Run it::

    python -m harvestkit tidal_albums [--output DIR] [--delay SECS] [--limit N]
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from harvestkit.engine import Page, Source, register, run_cli

from pytidal.harvest._page import get_page, og, scan, split_title, title_of

BASE = "https://tidal.com/album/{}"
_ID_CHUNK = 500  # matches the original's per-batch page size


@register
class TidalAlbumsSource(Source):
    name = "tidal_albums"
    id_field = ""
    default_delay = 1.0
    row_options = ("start", "end")

    user_agent = "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0"
    accept = "text/html,application/xhtml+xml"

    default_start = 1
    default_end = 10_000_000

    def __init__(self, **kw):
        super().__init__(**kw)
        self.start = self.default_start
        self.end = self.default_end

    @classmethod
    def add_cli_arguments(cls, parser):
        parser.add_argument("--start", type=int, default=cls.default_start,
                            help="first Tidal ID to scan")
        parser.add_argument("--end", type=int, default=cls.default_end,
                            help="last Tidal ID to scan")

    def configure(self, args):
        self.start = getattr(args, "start", self.default_start)
        self.end = getattr(args, "end", self.default_end)

    def initial_cursor(self) -> int:
        return self.start

    def session(self):
        if getattr(self, "_session", None) is None:
            try:
                from unblock_requests import CloudflareSession
                s = CloudflareSession()
            except ImportError:
                import requests
                s = requests.Session()
            s.headers.update({"User-Agent": self.user_agent, "Accept": self.accept})
            self._session = s
        return self._session

    def _fetch_album(self, tidal_id: int) -> Optional[Dict[str, Any]]:
        self.throttle.wait()
        url = BASE.format(tidal_id)
        page = get_page(self.session(), url)
        if page is None:
            return None
        title = title_of(page, url)
        if title is None:
            return None

        description = og(page, "description")
        artist, name = split_title(title, description)
        return {
            "tidal_id": tidal_id,
            "title": title,
            "artist": artist,
            "name": name,
            "description": description,
            "image_url": og(page, "image"),
            "url": f"https://tidal.com/album/{tidal_id}",
        }

    def fetch(self, cursor: int) -> Page:
        start = int(cursor)
        if start > self.end:
            return [], None
        rows, next_id = scan(self._fetch_album, start, min(start + _ID_CHUNK, self.end + 1))
        return rows, None if next_id > self.end else next_id


if __name__ == "__main__":
    raise SystemExit(run_cli(TidalAlbumsSource))
