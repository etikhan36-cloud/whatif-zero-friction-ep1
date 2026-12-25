"""CLI checker for episode manifests and Google Colab notebooks."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .schema import validate_episode, validate_notebook


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="colab-anim-check",
        description="Validate episode JSON manifests and Colab .ipynb notebooks (no GPU needed).",
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Repository directory to scan (default: current directory).",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    errors: list[str] = []
    manifest = root / "script_and_scenes.json"
    if manifest.exists():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{manifest.name}: invalid JSON ({exc})")
        else:
            errors.extend(validate_episode(data))
            print(f"Checked manifest: {manifest.name} ({len(data.get('scenes', []))} scenes)")

    notebooks = sorted(root.glob("*.ipynb"))
    for nb in notebooks:
        nb_errs = validate_notebook(nb)
        errors.extend(nb_errs)
        print(f"Checked notebook: {nb.name} ({'OK' if not nb_errs else f'{len(nb_errs)} error(s)'})")

    if errors:
        print("\nValidation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nAll checks passed!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
