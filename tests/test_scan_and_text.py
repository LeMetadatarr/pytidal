"""Failed requests, artist names and entities. The page texts have the form of tidal.com pages."""
import json

import pytest
import requests

from pytidal.harvest.tidal_albums import TidalAlbumsSource
from pytidal.harvest.tidal_artists import TidalArtistsSource
from pytidal.harvest.tidal_tracks import TidalTracksSource

SOURCES = [TidalAlbumsSource, TidalTracksSource, TidalArtistsSource]
FAILURES = [429, 500, 503, 403, requests.ConnectionError("down"), requests.Timeout("slow")]


def page(title, description, image="https://resources.tidal.com/images/x.jpg"):
    return (f'<meta property="og:title" content="{title}" /><meta property="og:description" content="{description}" />'
            f'<meta property="og:image" content="{image}" />')


class Site:
    """Answers each id with a page, except the ids in ``answers``: a status, or an error to raise."""

    def __init__(self, answers=()):
        self.answers = dict(answers)
        self.asked = []

    def get(self, url, **kwargs):
        tidal_id = int(url.rsplit("/", 1)[1])
        self.asked.append(tidal_id)
        answer = self.answers.get(tidal_id, 200)
        if isinstance(answer, Exception):
            raise answer
        response = requests.Response()
        response.status_code = answer
        response.encoding = "utf-8"
        response._content = page(f"A - T{tidal_id}", f"Listen to T{tidal_id} on TIDAL").encode()
        return response


def harvest(source_cls, site, folder, end=5):
    source = source_cls(delay=0)
    source._session, source.start, source.end = site, 1, end
    source.run(folder)


def ids(source_cls, folder):
    file = folder / f"{source_cls.name}.jsonl"
    return [json.loads(line)["tidal_id"] for line in file.read_text().splitlines()] if file.exists() else []


@pytest.mark.parametrize("source_cls", SOURCES)
@pytest.mark.parametrize("failure", FAILURES, ids=str)
@pytest.mark.parametrize("failed_id", [1, 3, 5])
def test_a_failed_request_stops_the_scan_and_the_next_run_starts_at_that_id(source_cls, failure, failed_id, tmp_path):
    with pytest.raises(requests.RequestException):
        harvest(source_cls, Site({failed_id: failure}), tmp_path)
    assert ids(source_cls, tmp_path) == list(range(1, failed_id))

    site = Site()
    harvest(source_cls, site, tmp_path)
    assert site.asked == list(range(failed_id, 6))
    assert ids(source_cls, tmp_path) == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("source_cls", SOURCES)
def test_a_missing_id_is_skipped_and_the_scan_completes(source_cls, tmp_path):
    harvest(source_cls, Site({1: 404, 3: 404, 5: 404}), tmp_path)
    assert ids(source_cls, tmp_path) == [2, 4]
    site = Site()
    harvest(source_cls, site, tmp_path)
    assert site.asked == []


def row_of(source_cls, html):
    response = requests.Response()
    response.status_code, response._content, response.encoding = 200, html.encode(), "utf-8"
    source = source_cls(delay=0)
    source.end = 1
    source._session = type("Session", (), {"get": lambda self, url, **kwargs: response})()
    return source.fetch(1)[0][0]


@pytest.mark.parametrize("source_cls", [TidalAlbumsSource, TidalTracksSource])
@pytest.mark.parametrize("title, description, artist", [
    ("U2 - Achtung Baby", "Listen to Achtung Baby on TIDAL", "U2"),
    ("Jay-Z - The Blueprint", "Listen to The Blueprint on TIDAL", "Jay-Z"),
    ("Jay-Z - 4:44 - Live", "Listen to 4:44 - Live on TIDAL", "Jay-Z"),
    ("A - B - C", "Listen to C on TIDAL", "A - B"),
    ("Low | High - Song", "Listen to Song on TIDAL", "Low | High"),
    ("Sigur – Rós — X - Song", "Listen to Song on TIDAL", "Sigur – Rós — X"),
    ("Live on TIDAL - Song", "Listen to Song on TIDAL", "Live on TIDAL"),
    ("Oasis - Live on TIDAL", "Listen to Live on TIDAL on TIDAL", "Oasis"),
    ("Ben E. King - Stand by Me", "Listen to Stand by Me on TIDAL", "Ben E. King"),
    ("Simon &amp; Garfunkel - Mrs. O&#39;Leary", "Listen to Mrs. O&#39;Leary on TIDAL", "Simon & Garfunkel"),
    ("The Blueprint", "Album by Jay-Z", "Jay-Z"),
    ("The Blueprint", "Album by Jay-Z · 2001", "Jay-Z"),
    ("The Blueprint", "Album by Jay-Z - 2001", "Jay-Z"),
    ("The Blueprint", "Album by Jay-Z | 2001", "Jay-Z"),
    ("The Blueprint", "Album by Jay-Z on TIDAL", "Jay-Z"),
    ("The Blueprint", "", ""),
])
def test_the_artist_is_the_whole_name(source_cls, title, description, artist):
    assert row_of(source_cls, page(title, description))["artist"] == artist


@pytest.mark.parametrize("source_cls", SOURCES)
def test_no_text_field_keeps_an_html_entity(source_cls):
    row = row_of(source_cls, page("A &amp; B &#39;x&#x27; &quot;y&quot; &eacute;", "C &amp; D &lt;3 &#233;",
                                  "https://resources.tidal.com/i.jpg?a=1&amp;b=2"))
    assert row.get("title", row.get("name")) == "A & B 'x' \"y\" é"
    assert row["description"] == "C & D <3 é"
    assert row["image_url"] == "https://resources.tidal.com/i.jpg?a=1&b=2"


def test_an_entity_is_decoded_once():
    assert row_of(TidalAlbumsSource, page("A &amp;quot; B", ""))["title"] == "A &quot; B"
