#!/usr/bin/env bash
# Publie l'application sur le Space Hugging Face (sdk: docker).
#
#   pip install -U huggingface_hub   # fournit la commande « hf »
#   hf auth login                    # jeton « write » : https://huggingface.co/settings/tokens
#   bash scripts/deploy_space.sh
#
# Le Space reconstruit l'image Docker après l'envoi (2 à 5 minutes) :
# suivre l'onglet « Logs » du Space.
set -euo pipefail

SPACE="${SPACE:-Melizara/plant-detector}"
cd "$(dirname "$0")/.."

# 1. Le code, le modèle et les exemples ; suppression des fichiers de l'ancien Space statique.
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
  --delete "index.html" --delete "style.css" \
  --commit-message "Déploiement Docker : API FastAPI + interface Gradio"

# 2. Le README du Space, qui porte sa configuration (sdk: docker, app_port: 7860).
hf upload "$SPACE" space/README.md README.md --repo-type=space \
  --commit-message "Configuration du Space : sdk docker"

echo "Envoyé. Space : https://huggingface.co/spaces/$SPACE"
