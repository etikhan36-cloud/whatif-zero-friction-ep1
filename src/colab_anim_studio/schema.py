"""Episode manifest and Colab notebook validators (pure Python, zero GPU deps)."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any


REQUIRED_EPISODE_KEYS = ("title", "scenes")
REQUIRED_SCENE_KEYS = ("id", "chapter", "narration", "prompt_summary")


def validate_episode(data: dict[str, Any]) -> list[str]:
    """Return a list of human-readable validation errors (empty list means valid)."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Episode manifest must be a JSON object."]

    for key in REQUIRED_EPISODE_KEYS:
        if key not in data or not data[key]:
            errors.append(f"Missing or empty top-level key: '{key}'.")

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("'scenes' must be a non-empty list.")
        return errors

    seen_ids: set[str] = set()
    for idx, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            errors.append(f"Scene #{idx} must be an object.")
            continue
        for key in REQUIRED_SCENE_KEYS:
            if key not in scene or not str(scene[key]).strip():
                errors.append(f"Scene #{idx} missing required key '{key}'.")
        sid = scene.get("id")
        if isinstance(sid, str):
            if sid in seen_ids:
                errors.append(f"Duplicate scene id: '{sid}'.")
            seen_ids.add(sid)

    return errors


def validate_notebook(notebook_path: str | Path) -> list[str]:
    """Parse a Jupyter notebook and verify Python syntax of every code cell.

    Skips IPython shell/magic lines starting with '!' or '%'.
    """
    path = Path(notebook_path)
    errors: list[str] = []
    try:
        nb = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{path.name}: failed to parse JSON ({exc})."]

    cells = nb.get("cells")
    if not isinstance(cells, list) or not cells:
        return [f"{path.name}: 'cells' must be a non-empty list."]

    for idx, cell in enumerate(cells):
        if cell.get("cell_type") != "code":
            continue
        src_lines = cell.get("source", [])
        if isinstance(src_lines, str):
            src_lines = src_lines.splitlines(keepends=True)
        cleaned = [
            "" if line.lstrip().startswith(("!", "%")) else line
            for line in src_lines
        ]
        source = "".join(cleaned)
        try:
            ast.parse(source, filename=f"{path.name}:cell_{idx}")
        except SyntaxError as exc:
            errors.append(f"{path.name} cell #{idx}: syntax error on line {exc.lineno}: {exc.msg}")

    return errors
