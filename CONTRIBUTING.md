# Contributing

Ozma Widgets is a free community repository. Contributions are reviewed through
pull requests. Packs must be open source, versioned, and usable without Ozma
Connect or any other hosted service.

## Before opening a pull request

1. Add a new pack under `packs/<stable-id>/` or submit a new immutable version
   of an existing pack.
2. Include `manifest.json`, the widget IR or pack definition, every referenced
   asset, and the licence/attribution material required by those files.
3. Declare each asset with a safe pack-relative path, MIME type, byte size, and
   SHA-256 digest. Do not use absolute paths or make remote URLs the only copy
   of a required asset.
4. Record provenance honestly. Identify imported/adapted material and include
   its source and licence. Do not submit content unless you have the rights to
   distribute it under the declared licence.
5. Keep widget bindings declarative. Executable content is disabled by default;
   any executable asset needs an explicitly reviewed iframe or WASM sandbox
   declaration.
6. Update the pack version for changed content. Published versions are
   immutable; corrections use a new version, and unsafe versions may be yanked.

Community packs should use licences accepted by Ozma's current published-pack
policy: MIT, BSD-2-Clause, BSD-3-Clause, ISC, Apache-2.0, OFL-1.1, or CC0-1.0.
Non-commercial, personal-use-only, missing, and unknown licences are not
accepted by that policy. The seeded first-party `retro-gauges` manifest keeps
its original `AGPL-3.0-only WITH OzmaPluginException` metadata; it is not a
precedent for community submissions, and its source payload is incomplete.

## Pull-request review

Every pull request runs `.github/workflows/validate-packs.yml`. It checks the
manifest and Widget IR schemas, pack identity, declared asset paths, hashes and
byte sizes, provenance fields, and the community licence allowlist. Validation
is bounded to 200 payload files, 10 MiB per file, and 25 MiB per pack. The
incomplete first-party `retro-gauges` seed is explicitly skipped; it is not an
example or exemption for submitted community packs.

Maintainers review every proposed pack for:

- manifest and Widget IR schema compatibility;
- stable identity, version, size limits, safe paths, and matching asset hashes;
- licence compatibility, attribution, provenance, and permission/capability
  declarations;
- renderer safety, accessibility, and a usable preview where applicable;
- absence of credentials, private data, unlicensed third-party content, and
  unnecessary executable code.

Merge is not publication. A maintainer must explicitly approve a release after
all checks pass. Unreviewed pull requests must never appear in the public
catalogue.

## Publication status

CI validates contributions only. Merge does not publish a catalogue, release,
or signed index. Future publication work is separate and must not add a paid
marketplace or make local pack use depend on Connect.
