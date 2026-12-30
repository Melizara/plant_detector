from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from main import MAX_UPLOAD_BYTES, app
from plant_ai import diagnose, get_classifier
from plant_ai.knowledge import CLASSES
from plant_ai.model import preprocess

SAMPLES = Path(__file__).resolve().parent.parent / "samples"

# fichier d'exemple -> classe attendue
EXPECTED = {
    "tomate_mildiou.jpg": "tomato late blight",
    "pommier_tavelure.jpg": "apple apple scab",
    "mais_rouille.jpg": "corn maize common rust",
    "fraisier_sain.jpg": "strawberry healthy",
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "online", "classes": 38, "input_size": [224, 224]}


@pytest.mark.parametrize("filename,label", EXPECTED.items())
def test_predict_reconnait_les_exemples(client, filename, label):
    with open(SAMPLES / filename, "rb") as f:
        r = client.post("/predict", files={"file": (filename, f, "image/jpeg")})
    assert r.status_code == 200
    body = r.json()
    assert body["prediction"] == label
    assert body["confidence"] > 0.8
    assert body["diagnostic"]["label"] == label
    assert len(body["top"]) == 3
    assert body["top"][0]["label"] == label


def test_predict_top_k(client):
    with open(SAMPLES / "mais_rouille.jpg", "rb") as f:
        r = client.post("/predict?top_k=5", files={"file": ("a.jpg", f, "image/jpeg")})
    assert r.status_code == 200
    confidences = [c["confidence"] for c in r.json()["top"]]
    assert len(confidences) == 5
    assert confidences == sorted(confidences, reverse=True)


def test_predict_top_k_hors_limites(client):
    with open(SAMPLES / "mais_rouille.jpg", "rb") as f:
        r = client.post("/predict?top_k=0", files={"file": ("a.jpg", f, "image/jpeg")})
    assert r.status_code == 422


def test_predict_refuse_un_fichier_qui_n_est_pas_une_image(client):
    r = client.post("/predict", files={"file": ("a.txt", b"bonjour", "text/plain")})
    assert r.status_code == 400


def test_predict_refuse_un_fichier_vide(client):
    r = client.post("/predict", files={"file": ("a.jpg", b"", "image/jpeg")})
    assert r.status_code == 400


def test_predict_refuse_un_fichier_trop_gros(client):
    r = client.post("/predict", files={"file": ("a.jpg", b"0" * (MAX_UPLOAD_BYTES + 1), "image/jpeg")})
    assert r.status_code == 413


def test_predict_sans_fichier(client):
    assert client.post("/predict").status_code == 422


def test_interface_gradio_servie_a_la_racine(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "gradio" in r.text.lower()


def test_pretraitement_entre_0_et_1():
    # Le modèle fait lui-même x * 2 - 1 : il attend des pixels entre 0 et 1.
    tensor = preprocess(Image.new("RGB", (500, 300), (255, 0, 128)), (224, 224))
    assert tensor.shape == (1, 224, 224, 3)
    assert tensor.dtype == np.float32
    assert tensor.max() == pytest.approx(1.0)
    assert tensor.min() == pytest.approx(0.0)


def test_chaque_classe_a_sa_fiche():
    labels = get_classifier().labels
    assert sorted(labels) == sorted(CLASSES)
    for label in labels:
        d = diagnose(label)
        assert d.plante != "Plante inconnue", label
        assert d.saine == label.endswith("healthy")
        assert d.ensoleillement and d.sol and d.arrosage and d.entretien


def test_poivron_n_est_pas_confondu():
    assert diagnose("pepper bell healthy").plante == "Poivron"

def test_classes_liste_les_38_classes(client):
    r = client.get("/classes")
    assert r.status_code == 200
    assert len(r.json()) == 38
    assert r.json()[0]["label"] == "apple apple scab"


def test_classes_filtre_par_plante(client):
    r = client.get("/classes", params={"plante": "tomate"})
    assert r.status_code == 200
    classes = r.json()
    assert len(classes) == 10
    assert all(c["plante"] == "Tomate" for c in classes)
    assert sum(c["saine"] for c in classes) == 1


def test_classes_plante_inconnue(client):
    r = client.get("/classes", params={"plante": "banane"})
    assert r.status_code == 200
    assert r.json() == []
