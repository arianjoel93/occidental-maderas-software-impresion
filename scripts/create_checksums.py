"""Write SHA-256 checksums for release artifacts."""

from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path


def digest(path: Path) -> str:
    checksum = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, default=Path("SHA256SUMS.txt"))
    args = parser.parse_args()

    lines = []
    for artifact in sorted(args.artifacts, key=lambda item: item.name.lower()):
        if not artifact.is_file():
            parser.error(f"Artifact not found: {artifact}")
        lines.append(f"{digest(artifact)} *{artifact.name}")
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
