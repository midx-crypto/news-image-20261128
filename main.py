#!/usr/bin/env python3
"""Write the entry image to the output directory.

The image is bundled beside this script; this program copies it to
$MAKEFUN_OUTPUT_DIR/entry.png and verifies its SHA-256 before finishing.
"""
import hashlib
import os
import shutil

EXPECTED_SHA256 = "bdd73be70a13f374fcce4e8787c0a08969438151d68d227d48b440ea8c5e5dcc"
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    out_dir = os.environ["MAKEFUN_OUTPUT_DIR"]
    dst = os.path.join(out_dir, "entry.png")
    assert sha256_of(SRC) == EXPECTED_SHA256, "bundled entry.png hash mismatch"
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, dst)
    assert sha256_of(dst) == EXPECTED_SHA256, "copied entry.png hash mismatch"
    assert os.path.getsize(dst) <= 1048576, "entry.png over the 1 MiB limit"
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")


if __name__ == "__main__":
    main()
