from typing import Literal

from pydantic import BaseModel


class PredictIn(BaseModel):
    Pregnancies: float
    Glucose: float
    BMI: float
    Age: float


class User(BaseModel):
    username: str
    password: str
    role: Literal["user", "admin"] = "user"


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class PredictOut(BaseModel):
    prediction: Literal[0, 1]
