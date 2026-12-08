# Quallenkino-Welten

[![Buy me a coffee](https://img.shields.io/badge/☕_Buy_me_a_coffee-PayPal-0070ba?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/DrdotHouse)

Disney+-like "worlds" (Marvel, Star Wars, DC, Pixar, Disney, DreamWorks, Illumination, Wizarding World, Middle-earth, James Bond, Jurassic Park, Studio Ghibli, Bud Spencer & Terence Hill, Star Trek, Alien & Predator, horror classics, Fast & Furious, Mission: Impossible, Planet of the Apes) as a list for the Jellyfin plugin [Quallenkinoplugin für Jellyfin](https://github.com/DrdotHouse2106/Quallenkino-Empfehlungen) (formerly "Local Recommendations"). The plugin loads the list daily; the library is not changed.

Plugin URL (default since LocalRecs 12.12.0, setting "Welten-Liste"): `https://raw.githubusercontent.com/DrdotHouse2106/Quallenkino-Welten/main/welten.json`

- `regeln.json` – rules, TMDB sources, **manually added titles and exclusions** (edit this file).
  Besides IDs, `tmdb.suche` (`{ "titel", "jahr", "typ" }`, year ±1), `tmdb.sammlungen_suche` (English collection names) and `tmdb.firmen_suche` (`{ "name", "min_stimmen" }`) are resolved via TMDB search in the workflow; results and misses are logged. Placeholder titles (`Untitled …`) are never taken and are removed from existing lists.
  Optional `abschnitte` per world: sections of the normal world view (like the rows of the brand tiles on Disney+), first matching rule wins (`typ`, `genres`, `ohne_genres`, `ab_jahr`, `bis_jahr`, `reihen`, `reihen_suche`, `firmen`, `name_muster`, `tmdb`, `titel_suche`, `je_reihe`, `min_stimmen_fehlend`); the script stores `jahr`, `genres`, `reihe`, `firmen`, `stimmen` per title once from TMDB and writes the `abschnitt` (plugin 12.61.0+).
  Optional field `chronologie` per world: in-story order (sections `{ "abschnitt": … }` and titles `{ "tmdb", "typ", "label", "staffeln" }`, a series may appear several times with different seasons); the plugin (12.55.0+) offers „Chronologisch (Handlungszeit)“ from it. The script validates it: malformed entries stop the update; titles not in the world and seasons TMDB does not know show up as warnings in the Actions run.
- Each world may have a `logo` or a list of logos in order of preference (`fanart:collection/{id}` etc. via fanart.tv with a key in the plugin settings, https link, e.g. a TMDB company logo, or a path relative to `welten.json`) `aliase` (former IDs) and `trailer` (optional: the title whose local trailer plays behind the world, TMDB ID or `{ "imdb": …, "typ": … }`; otherwise plugin 12.16.0+ uses the most recently added title with a local trailer); brand logos are deliberately not stored as files here.
- `welten.json` – generated list for the plugin (do not edit).
- `scripts/aktualisieren.py` – builds `welten.json` from `regeln.json` and TMDB. Manual entries are never lost (they live in `regeln.json`, which the script only reads), and titles once in `welten.json` stay unless excluded.

The GitHub Action runs weekly, on changes to `regeln.json` and on demand. It needs a repository secret `TMDB_API_KEY` (TMDB v3 API key or v4 read token); without it only `regeln.json` changes are applied. Its commit message says what changed (e.g. "Welten aktualisiert: Marvel +2, DC −1", followed by the titles).

The `pruefen.yml` workflow runs on every pull request and on pushes to `main`: it runs the tests (`python3 -m unittest discover -s scripts` – script, form of `regeln.json`, profile image catalog `icons/icons.json`: every entry points to an existing file, no orphaned images) and checks that `regeln.json` can be applied. It needs no TMDB key.

Data: [TMDB](https://www.themoviedb.org). This product uses the TMDB API but is not endorsed or certified by TMDB.

## Support the project

Development costs time and money (servers, test devices, AI tools). If you like the project, a small donation is very welcome:

[![Donate via PayPal](https://img.shields.io/badge/Donate-PayPal-0070ba?logo=paypal&logoColor=white)](https://paypal.me/DrdotHouse)

### 🎮 Got a gamer streak too?

Then my other project might be just right for you: **[ZockerDB](https://zockerdb.de)** – your game
collection in one place. Track games, consoles and accessories (including barcode scanning with your
phone), rate and manage them, with price history, editions and PAL/USK details. Use it directly at
[zockerdb.de](https://zockerdb.de) or self-host [ZockerDB Basis](https://github.com/DrdotHouse2106/ZockerDBBasis) on your own server.

## Profile images (icons/)

[`icons/icons.json`](icons/icons.json) is the default catalog for profile images in LocalRecs 12.22.0+ (`https://raw.githubusercontent.com/DrdotHouse2106/Quallenkino-Welten/main/icons/icons.json`): a fixed color palette (`colors`) and categories of figures (`id`, `name`, `file` relative to the catalog or `url`, optional `fit` `contain`/`cover`). About 85 figures from [OpenMoji](https://openmoji.org/) plus 19 original drawings by DrdotHouse2106 (superheroes, fairy tales, space adventures – they only evoke well-known worlds, not official characters; source `icons/quellen/zeichnen.py`), all CC BY-SA 4.0 – see [`icons/LIZENZ.md`](icons/LIZENZ.md). Please only add images that may be redistributed freely.

