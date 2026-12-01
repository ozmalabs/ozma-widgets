# Widget authoring notes

This guide summarizes the Ozma Widget IR authoring guidance. The original
source is `docs/display-platform/authoring.md` in the public `ozmalabs/ozma`
repository. The copied Ozma schemas and source notices are retained here.

## IR principles

- Give each widget a stable identity and version; preserve source provenance.
- Use explicit units and coordinate origins.
- Keep data bindings declarative; do not embed renderer-specific expressions
  or scripts in bindings.
- Preserve unknown fields when transforming IR so extensions can round-trip.
- Reference assets by pack-relative path and SHA-256, not machine paths or
  network-only URLs.
- Keep display wire projections bounded; include full IR/source and large
  assets in the pack.

## Data and safety

Declare the smallest required capabilities and permissions. Do not request
network access for a widget that can work from supplied fields. Executable
assets must declare a supported sandbox and require maintainer review; ordinary
pack installation never grants arbitrary code execution.

## Accessibility

Provide text equivalents for important values and states, do not use colour as
the only signal, respect reduced-motion settings, keep focus visible, and avoid
content that flashes or animates without a bounded purpose. Include a preview
that represents the widget when the target supports one.
