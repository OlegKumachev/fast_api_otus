import secrets
from fastapi import Depends, FastAPI, HTTPException, status
import numpy as np
import onnxruntime as ort
from infer import create_run
from schemas import PredictIn, PredictOut
from pathlib import Path
from fastapi.security import HTTPBasic, HTTPBasicCredentials


security = HTTPBasic()
MODEL_PATH = Path(__file__).parent / "diabetes_model.onnx"

session = ort.InferenceSession(str(MODEL_PATH), providers=["CPUExecutionProvider"])
app = FastAPI()


def verify_user(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, "demo_user")
    correct_password = secrets.compare_digest(credentials.password, "demo_pass")
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Hello world"}


@app.post("/predict")
async def post_prediction(
    prediction: PredictIn, username: str = Depends(verify_user)
) -> PredictOut:
    data = np.array(
        [[prediction.Pregnancies, prediction.Glucose, prediction.BMI, prediction.Age]],
        dtype=np.float32,
    )
    return {"prediction": int(0.5 <= create_run(session, data))}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
