"""Génère space_static/plant_data.json depuis plant_ai (libellés + fiches).

    python scripts/build_static.py

La version statique du Space (inférence dans le navigateur) lit ce fichier :
les fiches restent écrites à un seul endroit, plant_ai/knowledge.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from plant_ai import diagnose  # noqa: E402
from plant_ai.model import LABELS_PATH, load_labels  # noqa: E402


def main() -> None:
    labels = load_labels(LABELS_PATH)
    data = {"input_size": 224, "classes": [diagnose(label).to_dict() for label in labels]}
    out = ROOT / "space_static" / "plant_data.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{out.relative_to(ROOT)} : {len(labels)} classes")


if __name__ == "__main__":
    main()
