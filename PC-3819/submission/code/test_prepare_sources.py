#!/usr/bin/env python3
"""Offline tests for prepare_sources.py; caller supplies the pinned local bytes."""
from __future__ import annotations

import argparse
import io
import json
import tarfile
import tempfile
from pathlib import Path

import prepare_sources as ps


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, action="append", default=[], required=True)
    args = parser.parse_args()
    manifest = ps.load_manifest(ps.DEFAULT_MANIFEST)
    specs = ps.input_specs(manifest, ps.DEFAULT_IDS)
    with tempfile.TemporaryDirectory(prefix="pc3819-source-test-") as td:
        root = Path(td)
        staging = root / "downloads"
        for spec in specs:
            source, mode = ps.fetch(spec, args.source_dir, staging, True)
            assert mode == "local"
            assert ps.sha256(source) == spec["sha256"]
        grier = next(x for x in specs if x["id"] == "1711.03114")
        bad = root / str(grier["filename"])
        good = ps.find_local(args.source_dir, str(grier["filename"]), "1711.03114")
        assert good is not None
        data = bytearray(good.read_bytes())
        data[-1] ^= 1
        bad.write_bytes(data)
        try:
            ps.fetch(grier, [root], staging, True)
        except ValueError:
            bad_hash_rejected = True
        else:
            bad_hash_rejected = False
        assert bad_hash_rejected
        tarpath = root / "unsafe.source"
        with tarfile.open(tarpath, "w") as archive:
            payload = b"bad"
            info = tarfile.TarInfo("../main.tex")
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
        try:
            with tarfile.open(tarpath, "r") as archive:
                ps.safe_tex_member(archive, "main.tex")
        except ValueError:
            unsafe_rejected = True
        else:
            unsafe_rejected = False
        assert unsafe_rejected
    print(json.dumps({"inputs_verified": len(specs), "bad_hash_rejected": True,
                      "unsafe_tar_member_rejected": True}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
