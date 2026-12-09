from typing import Literal

from pydantic import BaseModel


class PredictIn(BaseModel):
    Pregnancies: float
    Glucose: float
    BMI: float
    Age: float


class PredictOut(BaseModel):
    prediction: Literal[0, 1]
