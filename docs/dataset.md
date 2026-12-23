# Dataset
<!-- agent-hint
covers: fields of the album, track and artist rows
source: pytidal/harvest/_page.py, pytidal/harvest/tidal_albums.py, pytidal/harvest/tidal_artists.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: harvest.md
-->

Each source writes one JSON object on each line, in `{source}.jsonl`. The values come from the Open Graph tags of the page.

## Albums and tracks

| Field | Type | Content |
| :--- | :--- | :--- |
| `tidal_id` | integer | TIDAL id |
| `title` | string | The whole `og:title`, such as `U2 - Achtung Baby` |
| `artist` | string | Artist part. Empty when the page does not tell where it ends. `name` can then be the whole title |
| `name` | string | Name of the album or track |
| `description` | string | `og:description` |
| `image_url` | string | `og:image`, empty when the page has none |
| `url` | string | Address of the page |

The description decides where the artist ends, because a name can hold ` - `.

## Artists

The fields are `tidal_id`, `name`, `description`, `image_url` and `url`.

## Repeated rows

The sources have no id field for harvestkit, so it does not remove repeated rows.

---
[← Prev](harvest.md) · [Home](index.md)
