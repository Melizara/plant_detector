from functools import lru_cache

from .knowledge import Diagnostic, diagnose
from .model import InvalidImageError, PlantClassifier, Prediction, open_image


@lru_cache(maxsize=1)
def get_classifier() -> PlantClassifier:
    """Un seul modèle chargé en mémoire, partagé par l'API et l'interface."""
    return PlantClassifier()


__all__ = [
    "Diagnostic",
    "InvalidImageError",
    "PlantClassifier",
    "Prediction",
    "diagnose",
    "get_classifier",
    "open_image",
]
