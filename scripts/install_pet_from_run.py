#!/usr/bin/env python3
"""Package a finished hatch run into Codex pets (reads final/ under the run directory).

Default run for this repo: ``runs/hatch-jonp-coffee``. Destination follows
``package_custom_pet.py`` (``HATCH_PET_HOME`` / ``CODEX_HOME`` / ``~/.codex``).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def default_run_dir() -> Path:
    return repo_root() / "runs" / "hatch-jonp-coffee"


def package_script() -> Path:
    return (
        repo_root()
        / ".cursor"
        / "skills"
        / "hatch-pet"
        / "scripts"
        / "package_custom_pet.py"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run-dir",
        type=Path,
        default=default_run_dir(),
        help="Hatch run directory containing pet_request.json and final/spritesheet.webp",
    )
    parser.add_argument(
        "--codex-home",
        default="",
        help="Passed through to package_custom_pet.py when set (non-empty).",
    )
    parser.add_argument(
        "--output-dir",
        default="",
        help="Exact pet package directory; passed as --output-dir when set.",
    )
    args = parser.parse_args()

    run_dir = args.run_dir.expanduser().resolve()
    request_path = run_dir / "pet_request.json"
    spritesheet = run_dir / "final" / "spritesheet.webp"
    packer = package_script()

    if not request_path.is_file():
        raise SystemExit(f"missing pet_request.json: {request_path}")
    if not spritesheet.is_file():
        raise SystemExit(f"missing finalized spritesheet: {spritesheet}")
    if not packer.is_file():
        raise SystemExit(f"missing package script: {packer}")

    request = json.loads(request_path.read_text(encoding="utf-8"))
    pet_id = str(request.get("pet_id") or "").strip()
    display_name = str(request.get("display_name") or "").strip()
    description = str(request.get("description") or "").strip()
    if not pet_id or not display_name or not description:
        raise SystemExit("pet_request.json needs pet_id, display_name, and description")

    cmd: list[str] = [
        sys.executable,
        str(packer),
        "--pet-name",
        pet_id,
        "--display-name",
        display_name,
        "--description",
        description,
        "--spritesheet",
        str(spritesheet),
        "--force",
    ]
    if args.codex_home.strip():
        cmd.extend(["--codex-home", args.codex_home.strip()])
    if args.output_dir.strip():
        cmd.extend(["--output-dir", str(Path(args.output_dir).expanduser().resolve())])

    print("+ " + " ".join(cmd))
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
