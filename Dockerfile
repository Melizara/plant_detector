# Image du Space Hugging Face (sdk: docker) : interface Gradio sur « / », API sur /predict.
FROM python:3.12-slim

# Hugging Face lance le conteneur avec l'utilisateur 1000.
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    GRADIO_ANALYTICS_ENABLED=False
WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user plant_ai ./plant_ai
COPY --chown=user assets/plant_disease_model.tflite assets/plant_labels.txt ./assets/
COPY --chown=user samples ./samples
COPY --chown=user app.py main.py ./

EXPOSE 7860
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
