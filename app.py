"""Interface Gradio : téléverser la photo d'une feuille et lire le diagnostic.

Lancement seul (sans l'API) : `python app.py`.
Sur Hugging Face, `main.py` sert cette interface à la racine et l'API à côté.
"""

from __future__ import annotations

from pathlib import Path

import gradio as gr
from PIL import Image

from plant_ai import diagnose, get_classifier

SAMPLES_DIR = Path(__file__).resolve().parent / "samples"

DESCRIPTION = (
    "Prenez en photo **une seule feuille**, bien éclairée, sur un fond uni. "
    "Le modèle reconnaît 14 plantes et 26 maladies (38 classes du jeu PlantVillage). "
    "L'API est documentée sur [`/docs`](/docs)."
)


def _fiche(image: Image.Image | None) -> tuple[dict[str, float], str]:
    if image is None:
        return {}, "Téléversez une photo pour obtenir un diagnostic."

    classifier = get_classifier()
    predictions = classifier.predict(image, top_k=5)
    best = predictions[0]
    d = diagnose(best.label)

    scores = {diagnose(p.label).titre: p.confidence for p in predictions}

    etat = "✅ Feuille saine" if d.saine else f"⚠️ Maladie détectée : **{d.maladie}**"
    avertissement = ""
    if best.confidence < 0.5:
        avertissement = (
            "\n\n> Confiance faible : la photo est peut-être floue, ou la plante "
            "ne fait pas partie des 14 que le modèle connaît."
        )

    fiche = f"""### {d.plante} — {best.confidence * 100:.1f} %
{etat}{avertissement}

| | |
|---|---|
| Catégorie | {d.categorie} |
| Ensoleillement | {d.ensoleillement or "—"} |
| Sol | {d.sol or "—"} |
| Arrosage | {d.arrosage or "—"} |
| Entretien / traitement | {d.entretien or "—"} |
"""
    return scores, fiche


def build_demo() -> gr.Blocks:
    with gr.Blocks(title="Plant Detector") as demo:
        gr.Markdown("# 🌱 Plant Detector — diagnostic des maladies des feuilles")
        gr.Markdown(DESCRIPTION)
        with gr.Row():
            with gr.Column():
                image = gr.Image(type="pil", label="Photo de la feuille", sources=["upload", "webcam", "clipboard"])
                bouton = gr.Button("Analyser", variant="primary")
            with gr.Column():
                scores = gr.Label(num_top_classes=5, label="Probabilités")
                fiche = gr.Markdown()
        examples = sorted(str(p) for p in SAMPLES_DIR.glob("*.jpg"))
        if examples:
            gr.Examples(examples=examples, inputs=image, label="Exemples (PlantVillage)")
        bouton.click(_fiche, inputs=image, outputs=[scores, fiche], api_name="diagnostic")
        image.change(_fiche, inputs=image, outputs=[scores, fiche], api_name=False)
    return demo


if __name__ == "__main__":
    build_demo().launch(theme=gr.themes.Soft(primary_hue="green"))
