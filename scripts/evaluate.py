"""Évalue le modèle sur un échantillon d'images PlantVillage.

    python scripts/evaluate.py --par-classe 20

Télécharge N images par classe depuis github.com/spMohanty/PlantVillage-Dataset
(dossier raw/color, mis en cache dans data/plantvillage/), lance le même
pipeline que l'API (plant_ai) et écrit :
- docs/evaluation.md : précision globale, top-3, précision par classe ;
- docs/confusion.csv : matrice de confusion (lignes = vraie classe).

Attention : on ne sait pas quelles images ont servi à entraîner le modèle
(récupéré tout fait). Si l'échantillon en contient, le score est optimiste.
Variable GITHUB_TOKEN facultative, contre la limite de 60 appels/heure.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from plant_ai import diagnose, get_classifier  # noqa: E402

REPO = "spMohanty/PlantVillage-Dataset"
API = f"https://api.github.com/repos/{REPO}/contents/raw/color"
CACHE = ROOT / "data" / "plantvillage"


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "plant-detector-eval"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com"):
        req.add_header("Authorization", f"Bearer {token}")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2)
    raise RuntimeError("inaccessible")


def normalise(name: str) -> str:
    """« Corn_(maize)___Common_rust_ » -> « corn maize common rust »."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z]+", " ", name.lower())).strip()


def dossiers() -> dict[str, str]:
    entries = json.loads(_get(API))
    return {normalise(e["name"]): e["name"] for e in entries if e["type"] == "dir"}


def echantillon(dossier: str, n: int, rng: random.Random) -> list[Path]:
    cible = CACHE / dossier
    cible.mkdir(parents=True, exist_ok=True)
    deja = sorted(cible.glob("*"))
    if len(deja) >= n:
        return deja[:n]
    fichiers = json.loads(_get(f"{API}/{urllib.parse.quote(dossier)}"))
    fichiers = sorted((f for f in fichiers if f["type"] == "file"), key=lambda f: f["name"])
    choisis = rng.sample(fichiers, min(n, len(fichiers)))
    for f in choisis:
        chemin = cible / f["name"]
        if not chemin.exists():
            chemin.write_bytes(_get(f["download_url"]))
    return sorted(cible.glob("*"))[:n]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--par-classe", type=int, default=20, help="images par classe (défaut 20)")
    parser.add_argument("--graine", type=int, default=42)
    args = parser.parse_args()

    classifier = get_classifier()
    labels = classifier.labels
    index = {l: i for i, l in enumerate(labels)}
    rng = random.Random(args.graine)

    par_nom = dossiers()
    manquants = [l for l in labels if l not in par_nom]
    if manquants:
        sys.exit(f"Classes introuvables dans le jeu de données : {manquants}")

    n = len(labels)
    confusion = np.zeros((n, n), dtype=int)
    top3 = 0
    total = 0
    for label in labels:
        images = echantillon(par_nom[label], args.par_classe, rng)
        for chemin in images:
            probs = classifier.probabilities(Image.open(chemin))
            ordre = np.argsort(probs)[::-1]
            confusion[index[label], ordre[0]] += 1
            top3 += index[label] in ordre[:3]
            total += 1
        print(f"{label:48s} {confusion[index[label], index[label]]}/{len(images)}")

    precision = np.trace(confusion) / total
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)

    with open(docs / "confusion.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["vraie \\ prédite", *labels])
        for label, ligne in zip(labels, confusion):
            w.writerow([label, *ligne.tolist()])

    lignes = [
        "# Évaluation du modèle",
        "",
        f"Échantillon : {total} images PlantVillage ({args.par_classe} par classe, graine {args.graine}), "
        "pipeline identique à l'API. Produit par `python scripts/evaluate.py`.",
        "",
        "> Le modèle a été récupéré déjà entraîné : on ne sait pas si ces images faisaient partie "
        "de son jeu d'entraînement. Le score peut donc être optimiste.",
        "",
        f"- **Précision (top-1) : {precision * 100:.1f} %**",
        f"- Précision top-3 : {top3 / total * 100:.1f} %",
        "",
        "| Classe | Plante | État | Bonnes réponses | Confondue le plus souvent avec |",
        "|---|---|---|---|---|",
    ]
    for i, label in enumerate(labels):
        d = diagnose(label)
        ligne = confusion[i].copy()
        ligne[i] = 0
        erreur = f"{labels[int(ligne.argmax())]} ({ligne.max()})" if ligne.max() else "—"
        lignes.append(
            f"| `{label}` | {d.plante} | {'saine' if d.saine else d.maladie} | "
            f"{confusion[i, i]}/{confusion[i].sum()} | {erreur} |"
        )
    (docs / "evaluation.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"\nPrécision top-1 : {precision * 100:.1f} %  —  top-3 : {top3 / total * 100:.1f} %  ({total} images)")


if __name__ == "__main__":
    main()
