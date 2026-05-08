from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
RESOURCE_HANDOFF_ROOT = REPO_ROOT / "resource_handoff"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a resource handoff bundle from a resource manifest."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--resource",
        help="Resource handoff id, e.g. cigarrin.",
    )
    group.add_argument(
        "--manifest",
        help="Path to a resource handoff manifest, relative to repo root or absolute.",
    )
    return parser.parse_args()


def resolve_manifest_path(*, resource: str | None, manifest: str | None) -> Path:
    if resource is not None:
        return (RESOURCE_HANDOFF_ROOT / resource / "manifest.json").resolve()

    assert manifest is not None
    manifest_path = Path(manifest)
    if manifest_path.is_absolute():
        return manifest_path.resolve()
    return (REPO_ROOT / manifest_path).resolve()


def load_manifest(manifest_path: Path) -> dict:
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def iter_manifest_files(manifest: dict, manifest_path: Path) -> list[str]:
    file_groups = (
        manifest.get("resource_files", []),
        manifest.get("documentation_files", []),
        manifest.get("shared_files", []),
        manifest.get("handoff_files", []),
    )
    glob_groups = (
        manifest.get("resource_globs", []),
        manifest.get("documentation_globs", []),
        manifest.get("shared_globs", []),
        manifest.get("handoff_globs", []),
    )

    ordered_paths: list[str] = []
    seen: set[str] = set()

    manifest_relpath = manifest_path.relative_to(REPO_ROOT).as_posix()
    for rel_path in [manifest_relpath, *manifest.get("handoff_files", [])]:
        if rel_path not in seen:
            ordered_paths.append(rel_path)
            seen.add(rel_path)

    notes_path = manifest_path.with_name("NOTES.md")
    if notes_path.exists():
        notes_relpath = notes_path.relative_to(REPO_ROOT).as_posix()
        if notes_relpath not in seen:
            ordered_paths.append(notes_relpath)
            seen.add(notes_relpath)

    for group in file_groups:
        for rel_path in group:
            if rel_path not in seen:
                ordered_paths.append(rel_path)
                seen.add(rel_path)

    for group in glob_groups:
        for pattern in group:
            for matched_path in sorted(REPO_ROOT.glob(pattern)):
                if matched_path.is_dir():
                    continue
                rel_path = matched_path.relative_to(REPO_ROOT).as_posix()
                if rel_path not in seen:
                    ordered_paths.append(rel_path)
                    seen.add(rel_path)

    return ordered_paths


def build_handoff(manifest_path: Path) -> Path:
    manifest = load_manifest(manifest_path)
    files_to_pack = iter_manifest_files(manifest, manifest_path)
    bundle_name = manifest["bundle_name"]

    build_dir = manifest_path.parent / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    zip_path = build_dir / bundle_name

    print(f"[bundle] Iniciando empaquetado en: {zip_path.name}")
    print(f"[manifest] {manifest_path.relative_to(REPO_ROOT)}")

    missing_files: list[str] = []
    packed_count = 0

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as bundle_zip:
        for rel_path in files_to_pack:
            full_path = REPO_ROOT / Path(rel_path)
            if full_path.exists():
                bundle_zip.write(full_path, rel_path)
                print(f"  [ok] Agregado: {rel_path}")
                packed_count += 1
            else:
                print(f"  [warn] No se encontro {rel_path}")
                missing_files.append(rel_path)

    print(f"\n[ok] Se han empaquetado {packed_count} archivos.")
    if missing_files:
        print(f"[warn] Faltaron {len(missing_files)} archivos del manifiesto.")
    print(f"[path] {zip_path}")
    return zip_path


def build_handoff_for_resource(resource: str) -> Path:
    manifest_path = resolve_manifest_path(resource=resource, manifest=None)
    return build_handoff(manifest_path)


def main() -> int:
    args = parse_args()
    manifest_path = resolve_manifest_path(
        resource=args.resource,
        manifest=args.manifest,
    )
    build_handoff(manifest_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
