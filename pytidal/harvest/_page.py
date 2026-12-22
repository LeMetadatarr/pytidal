"""What the three scans share: one page request, its Open Graph text, and the chunk loop."""
from __future__ import annotations

import html
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

import requests

Row = Dict[str, Any]


def get_page(session, url: str) -> Optional[str]:
    """Return the HTML of *url*, or ``None`` for a 404. Any other failure raises."""
    r = session.get(url, timeout=20, allow_redirects=True)
    if r.status_code == 404:
        return None
    if r.status_code != 200:
        raise requests.HTTPError(f"HTTP {r.status_code} for {url}")
    return r.text


def og(page: str, prop: str) -> str:
    """Return the decoded text of one Open Graph property, or an empty string."""
    m = re.search(rf'og:{re.escape(prop)}" content="([^"]*)"', page)
    return html.unescape(m.group(1)) if m else ""


def artist_of(title: str, description: str) -> str:
    """Return the artist of an album or track page.

    ``og:title`` is ``<artist> - <name>`` and ``og:description`` is ``Listen to
    <name> on TIDAL``. The name marks where the artist ends, so either may hold
    a hyphen. Some descriptions are ``Album by <artist> · <year>`` instead.
    """
    listen = re.fullmatch(r"Listen to (.+) on TIDAL", description, re.DOTALL)
    if listen:
        end = f" - {listen.group(1)}"
        return title[:-len(end)].strip() if title.endswith(end) else ""
    by = re.search(r"\bby\s+(.+?)(?:\s*[·•]|\s+[|–—-]\s|\s+on TIDAL$|$)", description, re.IGNORECASE)
    return by.group(1).strip() if by else ""


def scan(fetch_one: Callable[[int], Optional[Row]], start: int, stop: int) -> Tuple[List[Row], int]:
    """Fetch the ids from *start* up to *stop*. Return the rows and the next id.

    A failure ends the chunk early at the failed id, so its rows are saved with
    a cursor on that id. A failure on the first id raises.
    """
    rows = []
    for tidal_id in range(start, stop):
        try:
            row = fetch_one(tidal_id)
        except Exception:
            if tidal_id == start:
                raise
            return rows, tidal_id
        if row:
            rows.append(row)
    return rows, stop
