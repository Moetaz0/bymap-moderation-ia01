import hashlib
import io
import os
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException, Request, UploadFile
from PIL import Image, UnidentifiedImageError

from app.image_hash import THRESHOLD, build_index, closest
from app.preprocess import detect_script, preprocess
from app.rules import apply_rules
from app.schemas import TextRequest, TextResponse

DEFAULT_MODEL = "artifacts/baseline_tfidf_logreg.joblib"


@asynccontextmanager
async def lifespan(app: FastAPI):
    path = Path(os.getenv("MODEL_PATH", DEFAULT_MODEL))
    try:
        app.state.model = joblib.load(path)
        app.state.version = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    except Exception as exc:
        raise RuntimeError(
            f"Cannot load model '{path}': {exc!r}. "
            "Run: python eval/train_baseline.py, or set MODEL_PATH.") from exc
    app.state.threshold = float(os.getenv("REVIEW_THRESHOLD", "0.5"))
    folder = os.getenv("IMAGE_DIR", "data/images/originals")
    app.state.images = build_index(folder)
    if not app.state.images:
        raise RuntimeError(f"No reference images found in '{folder}'")
    yield


app = FastAPI(title="ByMap moderation", lifespan=lifespan)


@app.get("/health")
def health(request: Request):
    return {"status": "ok", "model_version": request.app.state.version}


@app.post("/moderate/text", response_model=TextResponse)
def moderate_text(body: TextRequest, request: Request):
    state = request.app.state
    text = preprocess(body.text)
    meta = {"script": body.script or detect_script(text),
            "script_source": "provided" if body.script else "detected",
            "model_version": state.version}

    decision = apply_rules(text)  # step 1: obvious cases
    if decision:
        return TextResponse(**decision, confidence=decision["score"],
                            probabilities={}, **meta)

    proba = state.model.predict_proba([text])[0]  # step 2: model
    probabilities = {str(c): round(float(p), 4) for c, p in zip(state.model.classes_, proba)}
    label = max(probabilities, key=probabilities.get)
    confidence = probabilities[label]
    review = confidence < state.threshold  # step 3: human review
    return TextResponse(
        label=label, score=confidence, confidence=confidence,
        probabilities=probabilities,
        step="human_review" if review else "model",
        reason="low model confidence" if review else "model prediction",
        needs_review=review, **meta)


@app.post("/moderate/image")
def moderate_image(file: UploadFile, request: Request):
    content = file.file.read(5_000_001)
    if len(content) > 5_000_000:
        raise HTTPException(413, "Image larger than 5 MB")
    try:
        with Image.open(io.BytesIO(content)) as image:
            name, distance = closest(image, request.app.state.images)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(422, "Not a readable image")
    reused = distance <= THRESHOLD
    return {"reused": reused, "match": name if reused else None,
            "distance": distance, "threshold": THRESHOLD,
            # a look-alike can match, so a human confirms every match
            "needs_review": reused}
