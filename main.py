"""API de diagnostic des maladies des feuilles, avec l'interface Gradio.

    uvicorn main:app --host 0.0.0.0 --port 7860

- `GET  /health`  : état du service et du modèle
- `POST /predict` : diagnostic d'une photo (multipart, champ `file`)
- `GET  /docs`    : documentation Swagger
- `GET  /classes` : 
- `/`             : interface Gradio
"""

from __future__ import annotations

from contextlib import asynccontextmanager

import gradio as gr
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from pydantic import BaseModel

from app import build_demo
from plant_ai import InvalidImageError, diagnose, get_classifier, open_image

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 Mo


class Candidate(BaseModel):
    label: str
    plante: str
    saine: bool
    maladie: str | None
    confidence: float


class DiagnosticOut(BaseModel):
    label: str
    plante: str
    categorie: str
    saine: bool
    maladie: str | None
    ensoleillement: str
    sol: str
    arrosage: str
    entretien: str


class PredictResponse(BaseModel):
    prediction: str
    confidence: float
    class_index: int
    diagnostic: DiagnosticOut
    top: list[Candidate]


class HealthResponse(BaseModel):
    status: str
    classes: int
    input_size: list[int]


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_classifier()  # charge le modèle au démarrage, pas à la première requête
    yield


app = FastAPI(
    title="Plant Detector API",
    description="Diagnostic des maladies des plantes à partir de la photo d'une feuille (MobileNetV2, 38 classes PlantVillage).",
    version="2.0.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse, tags=["service"])
def health() -> HealthResponse:
    classifier = get_classifier()
    return HealthResponse(status="online", classes=len(classifier.labels), input_size=list(classifier.input_size))


@app.post(
    "/predict",
    response_model=PredictResponse,
    tags=["diagnostic"],
    responses={
        400: {"description": "Fichier vide ou qui n'est pas une image"},
        413: {"description": "Image de plus de 10 Mo"},
    },
)
async def predict(
    file: UploadFile = File(..., description="Photo de la feuille (JPEG, PNG, WebP…)"),
    top_k: int = Query(3, ge=1, le=10, description="Nombre de classes les plus probables à renvoyer"),
) -> PredictResponse:
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="L'image dépasse 10 Mo.")
    if not data:
        raise HTTPException(status_code=400, detail="Le fichier est vide.")
    try:
        image = open_image(data)
    except InvalidImageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    predictions = get_classifier().predict(image, top_k=top_k)
    best = predictions[0]
    top = []
    for p in predictions:
        d = diagnose(p.label)
        top.append(
            Candidate(label=p.label, plante=d.plante, saine=d.saine, maladie=d.maladie, confidence=round(p.confidence, 4))
        )

    return PredictResponse(
        prediction=best.label,
        confidence=round(best.confidence, 4),
        class_index=best.index,
        diagnostic=DiagnosticOut(**diagnose(best.label).to_dict()),
        top=top,
    )

class ClassInfo(BaseModel):
    index: int
    label: str
    plante: str
    categorie: str
    saine: bool
    maladie: str | None


@app.get("/classes", response_model=list[ClassInfo], tags=["diagnostic"])
def classes(plante: str | None = Query(None, description="Filtrer par plante, ex. : Tomate")) -> list[ClassInfo]:
    resultat = []
    for index, label in enumerate(get_classifier().labels):
        d = diagnose(label)
        # À COMPLÉTER : si `plante` est donné et différent de d.plante (sans tenir compte des
        # majuscules : comparez les deux en .lower()), passer à la suite avec `continue`
        resultat.append(
            ClassInfo(index=index, label=label, plante=d.plante, categorie=d.categorie, saine=d.saine, maladie=d.maladie)
        )
    return resultat

# Monté en dernier : la racine « / » prend tout ce que les routes ci-dessus ne prennent pas.
app = gr.mount_gradio_app(app, build_demo(), path="/", theme=gr.themes.Soft(primary_hue="green"))
