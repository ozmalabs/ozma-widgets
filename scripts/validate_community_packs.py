#!/usr/bin/env python3
"""Deterministic, bounded validation for public community widget packs."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_LICENSES = {"MIT", "BSD-2-Clause", "BSD-3-Clause", "ISC", "Apache-2.0", "OFL-1.1", "CC0-1.0"}
PACK_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_FILES = 200
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PACK_BYTES = 25 * 1024 * 1024
EXCLUDED = {"retro-gauges": "incomplete first-party seed; not a community release"}


def fail(message: str) -> None:
    raise ValueError(message)


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        fail(f"{path.relative_to(ROOT)}: cannot read valid JSON: {exc}")


def schema_check(value, schema_path: Path, label: str) -> None:
    schema = load_json(schema_path)
    errors = sorted(Draft202012Validator(schema).iter_errors(value), key=lambda e: list(map(str, e.path)))
    if errors:
        fail(f"{label}: schema error at {list(errors[0].path)}: {errors[0].message}")


def safe_file(pack: Path, raw: object) -> tuple[str, Path]:
    if not isinstance(raw, str) or not raw or "\\" in raw:
        fail(f"{pack.name}: invalid asset path {raw!r}")
    path = PurePosixPath(raw)
    if not path.parts or path.is_absolute() or any(part in ("", ".", "..") for part in path.parts) or ":" in path.parts[0]:
        fail(f"{pack.name}: unsafe asset path {raw!r}")
    target = pack.joinpath(*path.parts)
    current = pack
    for part in path.parts:
        current = current / part
        if current.is_symlink():
            fail(f"{pack.name}: symlink asset path {raw!r}")
    if not target.is_file():
        fail(f"{pack.name}: missing regular file {raw!r}")
    return path.as_posix(), target


def validate_pack(pack: Path) -> None:
    if not PACK_ID.fullmatch(pack.name):
        fail(f"invalid pack directory name {pack.name!r}")
    manifest_path = pack / "manifest.json"
    manifest = load_json(manifest_path)
    schema_check(manifest, ROOT / "schema/asset-pack-v1.schema.json", str(manifest_path.relative_to(ROOT)))
    if manifest.get("id") != pack.name or manifest.get("type") != "widget_pack":
        fail(f"{pack.name}: manifest id must match directory and type must be widget_pack")
    if manifest.get("license") not in ALLOWED_LICENSES:
        fail(f"{pack.name}: licence is not on the community allowlist")
    if not (pack / "LICENSE").is_file() or (pack / "LICENSE").is_symlink():
        fail(f"{pack.name}: include a regular LICENSE file")
    provenance = manifest.get("provenance")
    if not isinstance(provenance, dict) or not all(isinstance(provenance.get(k), str) and provenance[k].strip() for k in ("type", "author", "method")):
        fail(f"{pack.name}: provenance requires non-empty type, author, and method")
    if provenance["type"] in {"imported", "adapted"} and not (isinstance(provenance.get("source"), str) and provenance["source"].strip()):
        fail(f"{pack.name}: imported/adapted provenance requires source")
    declared: dict[str, dict] = {}
    for asset in manifest.get("assets", []):
        if not isinstance(asset, dict):
            fail(f"{pack.name}: each assets entry must be an object")
        rel, target = safe_file(pack, asset.get("path"))
        if rel in declared:
            fail(f"{pack.name}: duplicate asset path {rel!r}")
        declared[rel] = asset
        content = target.read_bytes()
        if len(content) > MAX_FILE_BYTES:
            fail(f"{pack.name}: {rel} exceeds {MAX_FILE_BYTES} bytes")
        if asset.get("size") != len(content):
            fail(f"{pack.name}: declared size mismatch for {rel}")
        if asset.get("sha256", "").lower() != hashlib.sha256(content).hexdigest():
            fail(f"{pack.name}: SHA-256 mismatch for {rel}")
    checksums = manifest.get("checksums", {})
    if checksums:
        if checksums.get("algorithm") != "sha256" or checksums.get("files") != {p: a["sha256"] for p, a in sorted(declared.items())}:
            fail(f"{pack.name}: checksums.files must exactly match declared asset SHA-256 values")
    payload = set()
    total = 0
    for item in pack.rglob("*"):
        if item.is_symlink():
            fail(f"{pack.name}: symlink is not allowed: {item.relative_to(pack)}")
        if item.is_file() and item.name not in {"manifest.json", "LICENSE"}:
            rel = item.relative_to(pack).as_posix()
            payload.add(rel)
            total += item.stat().st_size
    if payload != set(declared):
        fail(f"{pack.name}: declared assets must exactly cover payload files (undeclared={sorted(payload-set(declared))}, missing={sorted(set(declared)-payload)})")
    if len(payload) > MAX_FILES or total > MAX_PACK_BYTES:
        fail(f"{pack.name}: pack exceeds file or total size limit")
    if "preview" in manifest:
        preview, _ = safe_file(pack, manifest["preview"])
        if preview not in declared:
            fail(f"{pack.name}: preview must reference a declared asset: {preview!r}")
    widget_ids = []
    for rel in sorted(payload):
        if rel.startswith("widgets/") and rel.endswith(".json") and not rel.endswith(".source.json"):
            ir_path = pack / rel
            ir = load_json(ir_path)
            schema_check(ir, ROOT / "schema/ir-v1.schema.json", str(ir_path.relative_to(ROOT)))
            source = ir.get("source")
            original = source.get("original") if isinstance(source, dict) else None
            if not isinstance(original, dict):
                fail(f"{pack.name}: {rel} must preserve a source.original record")
            source_rel, source_path = safe_file(pack, original.get("path"))
            source_asset = declared.get(source_rel)
            if source_asset is None or source_asset.get("sha256", "").lower() != original.get("sha256", "").lower():
                fail(f"{pack.name}: {rel} source.original must match a declared asset hash")
            if "size" in original and original["size"] != source_asset["size"]:
                fail(f"{pack.name}: {rel} source.original has incorrect size")
            if hashlib.sha256(source_path.read_bytes()).hexdigest() != source.get("source_hash", "").lower():
                fail(f"{pack.name}: {rel} source_hash does not match its original file")
            # Declared payload bytes and sizes were already verified above.
            for field in ("assets", "fonts"):
                for ref in ir.get(field, []):
                    path, _ = safe_file(pack, ref["path"])
                    asset = declared.get(path)
                    if asset is None or ref["sha256"].lower() != asset["sha256"].lower():
                        fail(f"{pack.name}: {rel} {field} reference {path!r} must match a declared asset hash")
                    if "size" in ref and ref["size"] != asset["size"]:
                        fail(f"{pack.name}: {rel} {field} reference {path!r} has incorrect size")
            widget_ids.append(ir.get("id"))
    if not widget_ids or manifest.get("widget_ids") != widget_ids:
        fail(f"{pack.name}: widget_ids must exactly match IDs in widgets/*.json IR files")
    print(f"OK {pack.name}: {len(declared)} assets, {len(widget_ids)} Widget IR document(s)")


def main() -> int:
    try:
        packs_dir = ROOT / "packs"
        if packs_dir.is_symlink() or not packs_dir.is_dir():
            fail("packs/ must be a real directory")
        for pack in sorted(packs_dir.iterdir()):
            if pack.name in EXCLUDED:
                print(f"SKIP {pack.name}: {EXCLUDED[pack.name]}")
                continue
            if pack.is_symlink() or not pack.is_dir():
                fail(f"unexpected entry in packs/: {pack.name}")
            validate_pack(pack)
    except (ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
