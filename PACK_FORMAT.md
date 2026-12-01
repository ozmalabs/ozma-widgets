# Pack format

The metadata contract is the copied
[`asset-pack-v1.schema.json`](schema/asset-pack-v1.schema.json); each widget IR
document uses [`ir-v1.schema.json`](schema/ir-v1.schema.json). The schemas are
copied from the public Ozma repository and retain their original `$id` values.

Each pack has this shape:

```text
packs/<pack-id>/
  manifest.json
  widget-ir.json         # one or more IR documents, when applicable
  LICENSE                # or another licence/notice file as required
  preview.png            # optional; must exist if declared
  assets/...
```

The manifest requires a stable `id`, `type`, `name`, `version`, `schema`, and
`license`. It should also include author, description, minimum Ozma/display
versions, capabilities, permissions, tags, and truthful provenance. Every
asset must have a pack-relative path, SHA-256, size, MIME type, and kind. Keep
all required files in the repository or release archive; a manifest alone is
not an installable widget pack.

Minimal metadata example (replace the hash and fields with real pack values):

```json
{
  "id": "example-status",
  "type": "widget_pack",
  "name": "Example Status",
  "version": "1.0.0",
  "schema": "org.ozma.asset-pack/1",
  "license": "Apache-2.0",
  "author": "contributor-id",
  "provenance": {
    "type": "original",
    "author": "contributor-id",
    "method": "authored"
  },
  "assets": [
    {
      "id": "widget-ir",
      "path": "widget-ir.json",
      "mime": "application/json",
      "sha256": "<64 lowercase hex characters>",
      "kind": "original",
      "size": 123
    }
  ]
}
```

The existing Ozma package reader accepts additional manifest fields. Keep
extensions documented and namespaced where possible. Never require an
`ozma_connect_url`, account, private service, or commercial listing to resolve
pack contents.

The current `AssetRepository.install()` path verifies and stores pack files;
it does not itself parse `widget-ir.json`, register its widgets with every
renderer, or make a pack's components appear automatically in every screen.
This repository format preserves and validates the IR payload. Renderer and
screen-editor integration remains a separate Ozma consumer responsibility.

## Validation

The copied Ozma licence/hash checker can check a manifest directly:

```sh
python3 scripts/check_display_licenses.py \
  --root . --mode published packs/<pack-id>/manifest.json
```

The seeded first-party pack uses an AGPL-family licence and is intentionally
not a community-published example; it requires its original first-party
handling. The copied checker does not validate JSON Schema, render output, or
produce an index. Those checks are planned for the repository's CI workflow.
