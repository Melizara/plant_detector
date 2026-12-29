---
title: Plant Detector
emoji: 🌱
colorFrom: green
colorTo: yellow
sdk: static
app_file: index.html
pinned: false
license: mit
short_description: Diagnostic des maladies des plantes à partir d'une photo.
---

# 🌱 Plant Detector

Photographiez une feuille : le modèle (MobileNetV2, 38 classes PlantVillage) reconnaît la plante et sa maladie,
puis donne les conseils d'entretien.

L'analyse se fait dans le navigateur (TensorFlow Lite en WebAssembly) : la photo n'est envoyée à aucun serveur.

- Code de l'IA, API FastAPI et pipeline : https://github.com/Melizara/plant_detector
