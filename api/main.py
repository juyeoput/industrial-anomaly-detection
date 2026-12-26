import os
import sys
from pathlib import Path
from typing import Annotated, Literal, Literal

import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "model"))
from window_ae import WindowAE  # noqa: E402
from window_ae import WindowAE  # noqa: E402
from window_pca import CONSECUTIVE, WINDOW, WindowPCA  # noqa: E402

MAX_READINGS = 2000  # upper limit per request
Value = Annotated[float, Field(allow_inf_nan=False)]


class ScoreRequest(BaseModel):
    model: Literal["pca", "ae"] = "pca"
    model: Literal["pca", "ae"] = "pca"
    sensors: list[str]            # column names of the readings
    readings: list[list[Value]] = Field(max_length=MAX_READINGS)  # oldest first, 3 min apart


class SensorShare(BaseModel):
    name: str
    share: float


class ScoreResponse(BaseModel):
    scores: list[float]           # one score per reading, starting at the 20th
    threshold: float
    alarm: bool                   # true if the last 3 scores are all above the threshold
    top_sensors: list[SensorShare]


def create_app(model_path=None, ae_path=None):
    models = {
        "pca": WindowPCA.load(model_path or os.getenv("MODEL_PATH", ROOT / "model" / "window_pca.npz")),
        "ae": WindowAE.load(ae_path or os.getenv("AE_MODEL_PATH", ROOT / "model" / "window_ae.npz")),
    }
    app = FastAPI(title="Anomaly detection model server")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/model")
    def info():
        model = models["pca"]  # both models expect the same sensors and window
        return {"sensors": model.sensors, "window": WINDOW,
                "consecutive": CONSECUTIVE, "threshold": model.threshold}

    @app.post("/score", response_model=ScoreResponse)
    def score(request: ScoreRequest):
        model = models[request.model]
        if sorted(request.sensors) != sorted(model.sensors):
            raise HTTPException(422, f"expected exactly these sensors: {model.sensors}")
        if len(request.readings) < WINDOW:
            raise HTTPException(422, f"need at least {WINDOW} readings")
        if any(len(row) != len(model.sensors) for row in request.readings):
            raise HTTPException(422, f"every reading needs {len(model.sensors)} values")

        # reorder columns to the order used in training
        order = [request.sensors.index(name) for name in model.sensors]
        readings = np.array(request.readings, dtype=np.float64)[:, order]

        scores = model.score(readings)
        recent = scores[-CONSECUTIVE:]
        alarm = len(recent) == CONSECUTIVE and bool((recent > model.threshold).all())
        return ScoreResponse(
            scores=scores.tolist(), threshold=model.threshold, alarm=alarm,
            top_sensors=[SensorShare(name=n, share=s) for n, s in model.top_sensors(readings)])

    return app
