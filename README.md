# Brainling

Brainling is a phone game about a creature that makes up its own mind: a small language model on the device is its brain.

This repository holds the pages of the game's site, [brainling.livid.work](https://brainling.livid.work/): the [page about the game](docs/index.md), the [privacy policy](docs/privacy.md), the [credits](docs/credits.md) and the [changelog](CHANGELOG.md).
It also holds the [form](site/report/form.html) by which a player reports a line of their creature's, and [what it sends and to where](REPORT-API.md).
The files under `site/` are copied over the site's root as they are.
The privacy policy stands in seventeen more languages, each at `docs/<language>/privacy.md`, and the page about the game in French too, at [`docs/fr/index.md`](docs/fr/index.md); the English pages are the originals, and a change of one is made in every language.
The folder `store/` holds the texts of the game's page on Google Play, a file for each language.
The game's code is not here.

Found a bug, or have a question? Write to [brainling@livid.work](mailto:brainling@livid.work) or open an issue.

## Publishing a change

The site is built by [www.livid.work](https://www.livid.work/) from this repository's tags.

1. Change the pages and add a section `## vX.Y.Z — YYYY-MM-DD` to `CHANGELOG.md`.
2. Run `python3 tests/check.py`.
3. Push the tag `vX.Y.Z`. The release workflow checks the pages, creates the release and tells www.livid.work, which rebuilds the site and the project's card.

The text and the pictures are © Mykola Palamarchuk, all rights reserved.
