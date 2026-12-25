# Harvest
<!-- agent-hint
covers: pytidal-harvest, id ranges, errors, resume, publishing
source: pytidal/harvest/__init__.py, pytidal/harvest/_page.py, pytidal/harvest/tidal_albums.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

There are three sources of [harvestkit](https://github.com/LeMetadatarr/harvestkit).

| Source | Pages | Last id by default | Ids in one step |
| :--- | :--- | ---: | ---: |
| `tidal_albums` | `tidal.com/album/{id}` | 10,000,000 | 500 |
| `tidal_tracks` | `tidal.com/track/{id}` | 100,000,000 | 500 |
| `tidal_artists` | `tidal.com/artist/{id}` | 2,000,000 | 1,000 |

```bash
pytidal-harvest --list
pytidal-harvest tidal_albums --output datasets --start 1 --end 100000
```

`--start` and `--end` select the ids. Both are part of the range. A run waits 1 second between requests, and `--delay` changes that. The other options are those of harvestkit, see its [documentation](https://github.com/LeMetadatarr/harvestkit/tree/dev/docs).

## Stops and resume

The rows and the position are saved after each step of ids. A run that you stop inside a step requests that step again. The next run continues from the saved position, so `--start` has an effect only on a new harvest.

The saved position is in `{source}_checkpoint.json`. When that file is gone, the next run renames the rows file to `{source}.jsonl.kept-1`, or the next free number, with a warning, and starts a new harvest. Rows that you put in the file before the first run are renamed in the same way.

A complete harvest does not continue with a larger `--end`. For more ids, use another `--output` folder. With `--refresh`, the new range replaces the old rows. When rows of the old file are not in the new one, also because a value changed, the old file stays as `{source}.jsonl.kept-1`, or the next free number, with a warning. This is so also for an id that Tidal removed, because the page for a removed id can also be a general page for a blocked client. Without `--output`, the files go to `~/.cache/metadatarr/scrapers`.

## Answers

| Answer | Effect |
| :--- | :--- |
| 404, or the title of a page without an entry | No row |
| Another status than 200, a page without `og:title`, a time-out after 20 seconds | The run saves the rows before this id and requests the id one more time. When that fails too, the run stops with the error. The first id of a step gets no second try |

The next run starts at the id that failed.

## Publish

`python -m harvestkit.publish --name tidal_albums --output datasets --license ID` publishes a file. It needs the extra `hf`, and you choose the licence.

---
[← Prev](index.md) · [Home](index.md) · [Next →](dataset.md)
