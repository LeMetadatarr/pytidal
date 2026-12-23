"""A refresh that lacks ids of the old file keeps it.

TIDAL gives a general page for an id with no entry, and nothing tells it from
a general page for a blocked client.
"""
import json

import pytest
from harvestkit import run_cli

from pytidal.harvest import tidal_albums, tidal_artists, tidal_tracks

SOURCES = [(tidal_albums, tidal_albums.TidalAlbumsSource),
           (tidal_tracks, tidal_tracks.TidalTracksSource),
           (tidal_artists, tidal_artists.TidalArtistsSource)]


def harvest(monkeypatch, module, source, folder, *args, general=()):
    def get_page(session, url):
        number = int(url.rsplit("/", 1)[1])
        title = "TIDAL" if number in general else f"Artist - Name {number}"
        return f'<meta property="og:title" content="{title}" />'

    monkeypatch.setattr(module, "get_page", get_page)
    run_cli(source, ["--output", str(folder), "--delay", "0", "--start", "1", "--end", "3", *args])


def ids(path):
    return [json.loads(line)["tidal_id"] for line in path.read_text().splitlines()]


@pytest.mark.parametrize("module, source", SOURCES)
def test_an_id_that_shows_the_general_page_stays_in_the_old_file(
        tmp_path, monkeypatch, module, source):
    harvest(monkeypatch, module, source, tmp_path)
    harvest(monkeypatch, module, source, tmp_path, "--refresh", general=(2,))

    assert ids(tmp_path / f"{source.name}.jsonl") == [1, 3]
    assert ids(tmp_path / f"{source.name}.jsonl.kept-1") == [1, 2, 3]


@pytest.mark.parametrize("module, source", SOURCES)
def test_a_refresh_of_general_pages_only_replaces_nothing(tmp_path, monkeypatch, module, source):
    harvest(monkeypatch, module, source, tmp_path)
    harvest(monkeypatch, module, source, tmp_path, "--refresh", general=(1, 2, 3))

    assert ids(tmp_path / f"{source.name}.jsonl") == [1, 2, 3]
