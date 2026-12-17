from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi_jwt import JwtAuthorizationCredentials
import numpy as np
import onnxruntime as ort
from pwdlib import PasswordHash

from db import FakeDataBaseUser
from security import access_security
from config import get_setting
from infer import create_run
from schemas import PredictIn, PredictOut, TokenOut, User
from pathlib import Path
from fastapi.security import OAuth2PasswordRequestForm


MODEL_PATH = Path(__file__).parent / "diabetes_model.onnx"

session = ort.InferenceSession(str(MODEL_PATH), providers=["CPUExecutionProvider"])

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")

app = FastAPI()


def verify_password(plain_password, hash_password):
    return password_hash.verify(plain_password, hash_password)


def get_password_hash(password):
    return password_hash.hash(password)


def authenticate_user(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    fake_db: Annotated[FakeDataBaseUser, Depends()],
):
    hashed_password = fake_db.find(form_data.username)
    if hashed_password is None:
        verify_password(form_data.password, DUMMY_HASH)
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(form_data.password, hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"sub": form_data.username}


def get_current_user(
    credentials: Annotated[JwtAuthorizationCredentials, Security(access_security)],
) -> dict:
    return credentials.subject


def login_required(user: Annotated[dict, Depends(get_current_user)]) -> dict:
    return user


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Hello world"}


@app.post("/auth/register")
async def register(user: User, db: Annotated[FakeDataBaseUser, Depends()]):
    if db.exists(user.username):
        raise HTTPException(
            status_code=409,
            detail="Пользователь уже зарегистрирован!",
        )
    db.add_user(user.username, get_password_hash(user.password))
    return {"username": user.username, "role": user.role}


@app.post("/auth/login")
async def login(
    payload: Annotated[dict, Depends(authenticate_user)],
) -> TokenOut:
    token = access_security.create_access_token(subject=payload)
    return TokenOut(
        access_token=token,
        expires_in=get_setting().access_token_expire_minutes * 60,
    )


@app.post("/predict")
async def post_prediction(
    prediction: PredictIn,
    user: Annotated[dict, Depends(login_required)],
) -> PredictOut:
    data = np.array(
        [[prediction.Pregnancies, prediction.Glucose, prediction.BMI, prediction.Age]],
        dtype=np.float32,
    )
    return {"prediction": int(0.5 <= create_run(session, data))}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
