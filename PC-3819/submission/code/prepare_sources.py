#!/usr/bin/env python3
"""Build the fixed PC-3819 source bundle from local files or pinned URLs.

The normal numerical replay uses the tracked CSV/JSON files under submission/data
and does not need a parent checkout or a user-specific cache.  This optional entry
point reconstructs the provenance bundle when the two arXiv source archives and the
Grier PDF are supplied locally, or downloads the exact bytes named in the manifest.
It verifies every byte before extraction and records only package-relative paths in
its report.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve()
PACKAGE = HERE.parents[2]
DEFAULT_MANIFEST = PACKAGE / "submission" / "data" / "source_manifest.json"
DEFAULT_OUTPUT = PACKAGE / "submission" / "data" / "source_build"
DEFAULT_IDS = ("2112.00052.source", "2512.13345.source", "1711.03114")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(PACKAGE.resolve()).as_posix()
    except ValueError:
        return "external-input"


def load_manifest(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data.get("inputs"), list):
        raise ValueError("manifest has no inputs list")
    return data


def input_specs(manifest: dict, selected: tuple[str, ...]) -> list[dict]:
    by_id = {str(x.get("id")): x for x in manifest["inputs"]}
    out = []
    for ident in selected:
        if ident not in by_id:
            raise KeyError(f"manifest has no input id {ident}")
        spec = dict(by_id[ident])
        spec["id"] = ident
        if not spec.get("url") or not spec.get("sha256"):
            raise ValueError(f"input {ident} lacks pinned URL or SHA-256")
        if spec.get("http") == "404":
            raise ValueError(f"input {ident} is recorded as an unavailable 404 source")
        out.append(spec)
    return out


def find_local(source_dirs: list[Path], filename: str, ident: str) -> Path | None:
    names = [filename]
    if ident != filename:
        names.append(ident)
    candidates: list[Path] = []
    for source_dir in source_dirs:
        candidates.extend(source_dir / name for name in names)
    candidates.extend((PACKAGE / "source_cache" / name for name in names))
    candidates.extend((PACKAGE / "submission" / "data" / "source_cache" / name for name in names))
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def fetch(spec: dict, source_dirs: list[Path], staging: Path, offline: bool) -> tuple[Path, str]:
    ident = str(spec["id"])
    filename = str(spec.get("filename") or ident)
    local = find_local(source_dirs, filename, ident)
    if local is not None:
        digest = sha256(local)
        if digest != spec["sha256"]:
            raise ValueError(f"SHA-256 mismatch for local {ident}: {digest} != {spec['sha256']}")
        return local, "local"
    if offline:
        raise FileNotFoundError(f"offline mode: no local file for {ident} ({filename})")
    staging.mkdir(parents=True, exist_ok=True)
    destination = staging / filename
    partial = destination.with_suffix(destination.suffix + ".part")
    try:
        with urllib.request.urlopen(spec["url"], timeout=60) as response, partial.open("wb") as out:
            shutil.copyfileobj(response, out)
        digest = sha256(partial)
        if digest != spec["sha256"]:
            raise ValueError(f"SHA-256 mismatch for downloaded {ident}: {digest} != {spec['sha256']}")
        partial.replace(destination)
    except Exception:
        # Keep a failed partial in the build directory for forensic inspection.
        raise
    return destination, "download"


def safe_tex_member(archive: tarfile.TarFile, basename: str) -> tuple[str, bytes]:
    matches = []
    for member in archive.getmembers():
        p = PurePosixPath(member.name)
        if p.is_absolute() or ".." in p.parts:
            raise ValueError(f"unsafe archive member: {member.name}")
        if p.name == basename and member.isfile():
            matches.append(member)
    if len(matches) != 1:
        raise ValueError(f"expected one {basename} in archive, found {len(matches)}")
    stream = archive.extractfile(matches[0])
    if stream is None:
        raise ValueError(f"cannot read archive member {matches[0].name}")
    return matches[0].name, stream.read()


def extract_tex(archive_path: Path, basename: str, destination: Path) -> dict:
    with tarfile.open(archive_path, mode="r:*") as archive:
        member, payload = safe_tex_member(archive, basename)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(payload)
    return {"archive_member": member, "output": relative(destination), "sha256": sha256(destination)}


def build_grier(pdf: Path, spec: dict, output: Path) -> dict:
    if pdf.read_bytes()[:4] != b"%PDF":
        raise ValueError(f"Grier input is not a PDF: {pdf}")
    output.mkdir(parents=True, exist_ok=True)
    target_pdf = output / "1711.03114.pdf"
    shutil.copyfile(pdf, target_pdf)
    text = output / "1711.03114.txt"
    try:
        subprocess.run(["pdftotext", "-layout", str(target_pdf), str(text)], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except FileNotFoundError as exc:
        raise RuntimeError("pdftotext is required for the Grier PDF build") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"pdftotext failed: {exc.stderr.strip()}") from exc
    expected = spec.get("text_sha256")
    got = sha256(text)
    if expected and got != expected:
        raise ValueError(f"pdftotext SHA-256 mismatch: {got} != {expected}")
    return {"pdf": relative(target_pdf), "pdf_sha256": sha256(target_pdf),
            "text": relative(text), "text_sha256": got}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--source-dir", type=Path, action="append", default=[],
                        help="directory containing pinned local bytes; repeat for multiple caches")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--offline", action="store_true", help="refuse network and require local bytes")
    parser.add_argument("--all", action="store_true", help="also fetch the four primary paper PDFs (not abs-page HTML)")
    args = parser.parse_args()
    manifest = load_manifest(args.manifest)
    selected = list(DEFAULT_IDS)
    if args.all:
        # 2305.01014 is recorded as cached extracted text from an abs-page
        # request; do not treat that HTML URL as a downloadable text source.
        for ident in ("2112.00052", "2512.13345", "2412.19665", "2305.08179"):
            if ident not in selected:
                selected.append(ident)
    specs = input_specs(manifest, tuple(selected))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    staging = args.output_dir / "downloads"
    archives = args.output_dir / "archives"
    tex_dir = args.output_dir / "tex"
    record = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "manifest": relative(args.manifest),
        "offline": bool(args.offline),
        "inputs": [],
        "pdftotext": None,
    }
    for spec in specs:
        ident = str(spec["id"])
        source, mode = fetch(spec, args.source_dir, staging, args.offline)
        digest = sha256(source)
        item = {"id": ident, "mode": mode, "source": relative(source), "sha256": digest,
                "expected_sha256": spec["sha256"]}
        if ident.endswith(".source"):
            target = archives / str(spec.get("filename") or ident)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            paper = ident.split(".")[0]
            basename = "main.tex" if ident.startswith("2112") else "apssamp.tex"
            extracted = extract_tex(target, basename, tex_dir / paper / basename)
            item["tex"] = extracted
        elif ident == "1711.03114":
            item["grier"] = build_grier(source, spec, args.output_dir / "grier")
            try:
                result = subprocess.run(["pdftotext", "-v"], check=True, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True)
                record["pdftotext"] = result.stdout.splitlines()[0] if result.stdout else "available"
            except Exception:
                record["pdftotext"] = "available (version query failed)"
        else:
            target = args.output_dir / "pdf" / str(spec.get("filename") or ident)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            item["output"] = relative(target)
        record["inputs"].append(item)
    report = args.output_dir / "build_manifest.json"
    report.write_text(json.dumps(record, indent=2, sort_keys=True) + chr(10), encoding="utf-8")
    print(json.dumps({"output": relative(args.output_dir), "inputs": len(record["inputs"]),
                      "report": relative(report)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
