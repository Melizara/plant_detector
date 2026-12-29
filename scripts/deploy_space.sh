#!/usr/bin/env bash
# Publie l'application sur le Space Hugging Face.
#
#   pip install -U huggingface_hub   # fournit la commande « hf »
#   hf auth login                    # jeton « write » : https://huggingface.co/settings/tokens
#   bash scripts/deploy_space.sh             # version statique (par défaut)
#   MODE=docker bash scripts/deploy_space.sh # API FastAPI + Gradio en Docker
#
# static : le modèle tourne dans le navigateur (space_static/). Aucun serveur, donc
#          aucun quota CPU : c'est la version en ligne.
# docker : l'API FastAPI et l'interface Gradio. Demande du CPU (cpu-basic), que le
#          compte n'a pas : le Space reste alors en pause (« Quota exceeded »).
set -euo pipefail

SPACE="${SPACE:-Melizara/plant-detector}"
MODE="${MODE:-static}"
cd "$(dirname "$0")/.."

case "$MODE" in
static)
  python scripts/build_static.py    # space_static/plant_data.json depuis plant_ai/knowledge.py
  # La page, son README (sdk: static) ; suppression des fichiers de la version Docker.
  hf upload "$SPACE" space_static . --repo-type=space \
    --delete "Dockerfile" --delete ".dockerignore" --delete "requirements.txt" \
    --delete "main.py" --delete "app.py" --delete "plant_ai/*" \
    --commit-message "Version statique : inférence dans le navigateur"
  # Le modèle et les exemples, aux chemins que lit app.js.
  hf upload "$SPACE" . . --repo-type=space \
    --include "assets/plant_disease_model.tflite" \
    --include "samples/*.jpg" \
    --commit-message "Modèle TFLite et photos d'exemple"
  ;;
docker)
  hf upload "$SPACE" . . --repo-type=space \
    --include "Dockerfile" \
    --include ".dockerignore" \
    --include "requirements.txt" \
    --include "main.py" \
    --include "app.py" \
    --include "plant_ai/*.py" \
    --include "assets/plant_disease_model.tflite" \
    --include "assets/plant_labels.txt" \
    --include "samples/*.jpg" \
    --delete "index.html" --delete "style.css" --delete "app.js" --delete "plant_data.json" \
    --commit-message "Déploiement Docker : API FastAPI + interface Gradio"
  # Le README du Space porte sa configuration (sdk: docker, app_port: 7860).
  hf upload "$SPACE" space/README.md README.md --repo-type=space \
    --commit-message "Configuration du Space : sdk docker"
  ;;
*)
  echo "MODE inconnu : $MODE (static ou docker)" >&2
  exit 1
  ;;
esac

echo "Envoyé ($MODE). Space : https://huggingface.co/spaces/$SPACE"
