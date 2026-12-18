# openverse-api — The Chronicles of Aetheria

Find **openly licensed** sounds and images for the series on [Openverse](https://openverse.org), download them under their production ID, and keep the credits automatically. Pipeline, IDs and specs: [`PRODUCTION_CONVENTIONS.md`](PRODUCTION_CONVENTIONS.md).

Use it to fill gaps that AI generation handles badly: real-world ambiences, foley, reference photos.

## Requirements

Python 3.9+. No packages to install. No account needed (optional `OPENVERSE_TOKEN` environment variable for higher rate limits).

## Usage

Search (by default only media that may be **used commercially and modified**):

```bash
python3 openverse.py search audio "blacksmith hammer anvil"
python3 openverse.py search images "volcano at night" --limit 5
python3 openverse.py search audio "wolf howl" --license cc0     # public domain only
```

Each result shows its title, creator, license and its Openverse **id**. Results are also saved in `results/`.

Download one result under its production ID (see `sfx-kit/catalog`):

```bash
python3 openverse.py download audio 0a1b2c3d-... --as WPN_HAMMER_ANVIL_01
```

This saves `downloads/WPN_HAMMER_ANVIL_01.wav`, its metadata (`.json`), and adds a line to **`CREDITS.md`**.

Print the credits:

```bash
python3 openverse.py credits
```

## Licenses — what you can use

| License | Commercial use | Modify | Credit required |
|---|---|---|---|
| CC0 / Public Domain (PDM) | ✅ | ✅ | No (but nice) |
| CC BY | ✅ | ✅ | **Yes** |
| CC BY-SA | ✅ | ✅ | **Yes**, and derivatives must be shared under the same license — avoid for the final episode |
| CC BY-NC, BY-ND, … | ❌ / limited | ❌ / limited | Excluded by default |

Openverse reports the license given by the source; check the source page (`page:` link) before final use. Put the `CREDITS.md` lines in the episode description.

## Files

| Path | In git? |
|---|---|
| `openverse.py`, `test_openverse.py` | yes |
| `CREDITS.md` | yes — keep it in git, it's the legal record |
| `downloads/`, `results/` | no (media files are large; see `.gitignore`) |

## Tests

```bash
python3 -m unittest -v test_openverse
```

The tests run offline.
