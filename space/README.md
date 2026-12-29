---
title: Plant Detector
emoji: 🌱
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
license: mit
short_description: Diagnostic des maladies des plantes à partir d'une photo.
---

# 🌱 Plant Detector

Photographiez une feuille : le modèle (MobileNetV2, 38 classes PlantVillage) reconnaît la plante et sa maladie, puis donne les conseils d'entretien.

- Interface : la page d'accueil de ce Space
- API : `POST /predict` (champ `file`), documentation sur `/docs`
- Code : https://github.com/Melizara/plant_detector

```bash
curl -F "file=@feuille.jpg" https://melizara-plant-detector.hf.space/predict
```
