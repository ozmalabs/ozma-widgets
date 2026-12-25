# Ozma Widgets

A free, open-source community source repository for Ozma UI components, widget
packs, and themes built around the Ozma Widget IR. Use the [community temperature card](packs/community-temperature-card/manifest.json)
as a source example. There are no paid listings, transactions, subscriptions, Connect
account requirements, or dependency on a hosted backend.

This repository contains source packs intended for local, offline use. A public index and
release archives are planned publication artifacts; this draft does not yet
generate or sign them.

## Repository layout

- `packs/<pack-id>/manifest.json` describes a versioned pack.
- Pack payload files live beside the manifest and are declared by relative path
  and SHA-256 in `assets`.
- `schema/ir-v1.schema.json` defines Ozma Widget IR v1.
- `schema/asset-pack-v1.schema.json` defines searchable pack metadata.
- `docs/` explains authoring and contribution rules.

The `retro-gauges` directory is a metadata seed from Ozma. Its source directory
contains only a manifest; no widget IR, payload assets, or preview are present,
so it is not currently a complete, installable release.

## Getting started

Read [the pack format](PACK_FORMAT.md) and [contribution guide](CONTRIBUTING.md)
before adding a pack. The source Ozma authoring guidance is summarized in
[`docs/widget-authoring.md`](docs/widget-authoring.md).

## Publication status

Pull requests and pushes to the main branch run deterministic pack validation.
This validation does not render packs or publish releases or an index. See [validation](PACK_FORMAT.md#validation) to repeat the source checks.
