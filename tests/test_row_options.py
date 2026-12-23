"""A refresh of another id range keeps the old file; of the same range, none."""
import json

import pytest
from harvestkit import run_cli

from pytidal.harvest.tidal_albums import TidalAlbumsSource
from pytidal.harvest.tidal_artists import TidalArtistsSource
from pytidal.harvest.tidal_tracks import TidalTracksSource

SOURCES = [(TidalAlbumsSource, "_fetch_album"), (TidalTracksSource, "_fetch_track"),
           (TidalArtistsSource, "_fetch_artist")]


def harvest(monkeypatch, source, method, folder, *args, gone=()):
    monkeypatch.setattr(source, method, lambda self, number:
                        None if number in gone else {"tidal_id": number})
    run_cli(source, ["--output", str(folder), *args])


def ids(path):
    return [json.loads(line)["tidal_id"] for line in path.read_text().splitlines()]


@pytest.mark.parametrize("source, method", SOURCES)
def test_the_same_range_drops_a_removed_id_and_keeps_no_file(
        tmp_path, monkeypatch, source, method):
    harvest(monkeypatch, source, method, tmp_path, "--start", "1", "--end", "3")
    harvest(monkeypatch, source, method, tmp_path, "--start", "1", "--end", "3",
            "--refresh", gone=(2,))

    assert ids(tmp_path / f"{source.name}.jsonl") == [1, 3]
    assert not list(tmp_path.glob("*.kept-*"))


@pytest.mark.parametrize("source, method", SOURCES)
def test_another_range_keeps_the_old_file(tmp_path, monkeypatch, source, method):
    harvest(monkeypatch, source, method, tmp_path, "--start", "1", "--end", "3")
    harvest(monkeypatch, source, method, tmp_path, "--start", "4", "--end", "6", "--refresh")

    assert ids(tmp_path / f"{source.name}.jsonl") == [4, 5, 6]
    assert ids(tmp_path / f"{source.name}.jsonl.kept-1") == [1, 2, 3]
