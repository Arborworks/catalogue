<img src="https://raw.githubusercontent.com/Arborworks/arbor/main/docs/media/logo/arborworks-logo.svg" alt="Arborworks logo" width="72" align="right">

# Arborworks mod catalogue

`catalogue.json` lists [Arbor](https://github.com/Arborworks/arbor) mods that hosting platforms can offer for
one-click install. Dan's Server Hosting reads it (RFC 0045): it pins the release chosen at selection time (URL
and SHA-256), and the server checks the SHA-256 again when it boots. A jar that does not match is refused.

## Format

A JSON array of entries:

| Field | Required | Meaning |
|-------|----------|---------|
| `id` | yes | The mod id (`id` in its `arbor-mod.properties`), lowercase `a-z 0-9 - _` |
| `name` | yes | Display name |
| `description` | yes | One sentence |
| `version` | yes | The release version, `X.Y.Z` |
| `url` | yes | `https://` URL of the released jar (a GitHub release asset) |
| `sha256` | yes | 64 lowercase hex digits: SHA-256 of that jar |
| `requires_arbor` | yes | Lowest Arbor version, e.g. `>=0.3.0` |
| `game_version` | yes | The Minecraft version, e.g. `26.3` |
| `source` | yes | The mod's source repository URL |

One entry per mod: a new release replaces the entry's `version`, `url` and `sha256`. Servers that already
selected the mod keep the release they pinned until it is changed for them.

## Adding or updating a mod

Open a pull request. Before that, run the validator from the repository root:

- `python3 scripts/validate.py` checks the format only.
- `python3 scripts/validate.py --download` also downloads the jar of every entry whose format is valid, and
  checks its SHA-256 and the `id` in its `arbor-mod.properties`.

CI runs the validator's unit tests and then the `--download` form.

## License

The catalogue data is CC0 1.0 (public domain). Each mod has its own license.
