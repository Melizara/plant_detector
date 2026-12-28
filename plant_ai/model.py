"""Inférence du modèle de diagnostic des feuilles (TFLite).

Le modèle est un MobileNetV2 (TensorFlow Hub) suivi de deux couches denses,
pour 38 classes PlantVillage. Sa première opération calcule `x * 2 - 1` :
il attend donc des pixels RGB **entre 0 et 1**. Une image envoyée en 0-255
ou en -1..1 donne des prédictions fausses.
"""

from __future__ import annotations

import io
import threading
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from ai_edge_litert.interpreter import Interpreter
from PIL import Image, ImageOps, UnidentifiedImageError

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
MODEL_PATH = ASSETS_DIR / "plant_disease_model.tflite"
LABELS_PATH = ASSETS_DIR / "plant_labels.txt"


class InvalidImageError(ValueError):
    """Le fichier reçu n'est pas une image lisible."""


@dataclass(frozen=True)
class Prediction:
    label: str
    index: int
    confidence: float


def load_labels(path: Path = LABELS_PATH) -> list[str]:
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def preprocess(image: Image.Image, size: tuple[int, int]) -> np.ndarray:
    """Image PIL -> tenseur float32 (1, H, W, 3) aux valeurs entre 0 et 1."""
    image = ImageOps.exif_transpose(image).convert("RGB")
    image = image.resize(size, Image.Resampling.BILINEAR)
    array = np.asarray(image, dtype=np.float32) / 255.0
    return np.expand_dims(array, axis=0)


def open_image(data: bytes) -> Image.Image:
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidImageError("Le fichier n'est pas une image valide.") from exc
    return image


class PlantClassifier:
    def __init__(self, model_path: Path = MODEL_PATH, labels_path: Path = LABELS_PATH):
        self.labels = load_labels(labels_path)
        self._interpreter = Interpreter(model_path=str(model_path))
        self._interpreter.allocate_tensors()
        # Un interpréteur TFLite ne se partage pas entre threads : l'API et
        # l'interface Gradio l'appellent en parallèle.
        self._lock = threading.Lock()
        self._input = self._interpreter.get_input_details()[0]
        self._output = self._interpreter.get_output_details()[0]
        _, height, width, _ = self._input["shape"]
        self.input_size = (int(width), int(height))

        n_outputs = int(self._output["shape"][-1])
        if n_outputs != len(self.labels):
            raise ValueError(
                f"Le modèle sort {n_outputs} classes, mais {Path(labels_path).name} en liste {len(self.labels)}."
            )

    def probabilities(self, image: Image.Image) -> np.ndarray:
        tensor = preprocess(image, self.input_size)
        with self._lock:
            self._interpreter.set_tensor(self._input["index"], tensor)
            self._interpreter.invoke()
            return self._interpreter.get_tensor(self._output["index"])[0].copy()

    def predict(self, image: Image.Image, top_k: int = 3) -> list[Prediction]:
        probs = self.probabilities(image)
        best = np.argsort(probs)[::-1][:top_k]
        return [Prediction(self.labels[i], int(i), float(probs[i])) for i in best]
