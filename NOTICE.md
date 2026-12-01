# Source and licence notices

- `schema/asset-pack-v1.schema.json` and `schema/ir-v1.schema.json` are copied
  from the public Ozma source repository. Their upstream `$id` values are
  preserved. See `licenses/Ozma-COPYING` and `licenses/AGPL-3.0.txt`.
- `scripts/check_display_licenses.py` is copied from the Ozma source repository
  with its SPDX header preserved.
- `packs/retro-gauges/manifest.json` is seeded from Ozma's built-in pack. Its
  `author`, `license`, and `provenance` fields are unchanged. The legacy
  `ozma_connect_url` was removed because this repository has no Connect
  dependency; the `preview` field was removed because the referenced file was
  absent from the source pack directory.
- Each pack's manifest licence governs that pack. The root Ozma notices govern
  copied Ozma materials. This notice records provenance; it is not a legal
  conclusion about licence compatibility.
