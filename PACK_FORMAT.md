# Pack format

The metadata contract is the copied
[`asset-pack-v1.schema.json`](schema/asset-pack-v1.schema.json); each widget IR
document uses [`ir-v1.schema.json`](schema/ir-v1.schema.json). The schemas are
copied from the public Ozma repository and retain their original `$id` values.

For a complete community example, see the [temperature card manifest](packs/community-temperature-card/manifest.json)
and its [Widget IR](packs/community-temperature-card/widgets/temperature-readout.json):

```text
packs/community-temperature-card/
  manifest.json
  LICENSE
  widgets/temperature-readout.json
  widgets/temperature-readout.source.json
  assets/temperature-readout-preview.svg
```

Set `id` to the directory name and `type` to `widget_pack`. Include `name`,
`version`, `schema`, `license` and [provenance](CONTRIBUTING.md). Include author,
description, minimum Ozma/display versions, capabilities, permissions and tags
where applicable. Keep all required files in the pack. The community
validator discovers `.json` files under `widgets/`, excluding `.source.json`.
List their IR IDs in `widget_ids` in sorted path order. A root `widget-ir.json`
alone does not count. Reference the original file in `source.original` and
record its SHA-256 in `source.source_hash`. If you include `source.original.size`,
it must match the declared byte size.

Declare every payload file in manifest `assets` with `id`, pack-relative `path`,
`sha256`, byte `size`, `mime` and `kind`. Keep `manifest.json` and `LICENSE`
outside that list. Use the same spelling and case in every reference. Avoid
pairs like `Cover.svg` and `cover.svg`: a case-insensitive checkout may only
retain one. Mixed-case names such as `fonts/Inter.woff2` are fine when used
consistently.

- `preview` is optional. If present, use a declared file path such as
  `assets/temperature-readout-preview.svg`, not the asset ID or a remote URL.
- Widget IR `assets` and `fonts` are optional. For each entry, match the
  declared path and SHA-256. Its `size` may be omitted; if supplied it must
  match. The manifest still needs the byte size, including zero for empty files.
- For ordinary non-executable references, set `"executable": false` explicitly
  as in the card. The copied IR schema otherwise applies its sandbox condition
  even when that flag is absent. `sandbox` may be omitted with explicit `false`.
  See [contribution rules](CONTRIBUTING.md) for executable assets.

The existing Ozma package reader accepts additional manifest fields. Keep
extensions documented and namespaced where possible. Never require an
`ozma_connect_url`, account, private service, or commercial listing to resolve
pack contents.

The current `AssetRepository.install()` path verifies and stores pack files;
it does not itself parse Widget IR, register its widgets with every
renderer, or make a pack's components appear automatically in every screen.
This repository format preserves and validates the IR payload. Renderer and
screen-editor integration remains a separate Ozma consumer responsibility.

## Validation

From the repository root, in a Python 3.12 environment with `jsonschema==4.23.0`,
run the same source checks as the [community workflow](.github/workflows/validate-packs.yml):

```sh
python -m unittest discover -s scripts -p test_offline_assets.py
python scripts/validate_community_packs.py
```

Expect an OK line for `community-temperature-card` and an explicit skip for
`retro-gauges`. The skip does not establish that a pack is installable.
The separate licence/hash checker can check a manifest directly:

```sh
python3 scripts/check_display_licenses.py \
  --root . --mode published packs/community-temperature-card/manifest.json
```

The seeded first-party pack uses an AGPL-family licence and is intentionally
not a community-published example; it requires its original first-party
handling. The copied checker does not validate JSON Schema, render output, or
produce an index. The community workflow validates schemas and assets. Rendering, signing and index publication are separate.
