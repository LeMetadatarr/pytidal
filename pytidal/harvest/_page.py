"""What the three scans share: one page request, its Open Graph text, and the chunk loop."""
from __future__ import annotations

import html
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

import requests

Row = Dict[str, Any]

# Titles of the pages that TIDAL gives for an id with no entry
_NO_ENTRY = {
    "TIDAL - High Fidelity Music Streaming",
    "TIDAL",
    "Music on TIDAL",
    "Not Found - TIDAL",
}


def get_page(session, url: str) -> Optional[str]:
    """Return the HTML of *url*, or ``None`` for a 404. Any other failure raises."""
    r = session.get(url, timeout=20, allow_redirects=True)
    if r.status_code == 404:
        return None
    if r.status_code != 200:
        raise requests.HTTPError(f"HTTP {r.status_code} for {url}")
    # without a charset, requests reads a text page as ISO-8859-1
    if "charset" not in r.headers.get("content-type", "").lower():
        r.encoding = "utf-8"
    return r.text


def og(page: str, prop: str) -> str:
    """Return the decoded text of one Open Graph property, or an empty string."""
    m = re.search(rf'og:{re.escape(prop)}" content="([^"]*)"', page)
    return html.unescape(m.group(1)) if m else ""


def title_of(page: str, url: str) -> Optional[str]:
    """Return ``og:title``, or ``None`` for a page that TIDAL marks as no entry.

    A page without the property is a block page or a changed layout, and raises.
    """
    title = og(page, "title")
    if not title:
        raise ValueError(f"no og:title in the page of {url}")
    return None if title in _NO_ENTRY else title


def split_title(title: str, description: str) -> Tuple[str, str]:
    """Return the artist and the name of an album or track page.

    ``og:title`` is ``<artist> - <name>`` and ``og:description`` is ``Listen to
    <name> on TIDAL``. The description decides where the artist ends, because
    either part may hold " - ". Some pages have only the name as the title, and
    ``Album by <artist> · <year>`` as the description. The artist is empty when
    the description does not tell it.
    """
    listen = re.fullmatch(r"Listen to (.+) on TIDAL", description, re.DOTALL)
    if listen:
        name = listen.group(1)
        end = f" - {name}"
        return (title[:-len(end)].strip() if title.endswith(end) else ""), name
    by = re.search(r"\bby\s+(.+?)(?:\s*[·•]|\s+[|–—-]\s|\s+on TIDAL$|$)", description, re.IGNORECASE)
    return (by.group(1).strip() if by else ""), title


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
