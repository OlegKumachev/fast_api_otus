# Diabetes Prediction API

JSON API-сервис на FastAPI для инференса ML-модели (`diabetes_model.onnx`) через `onnxruntime`.

Модель принимает признаки пациента и возвращает предсказание наличия диабета: `1` — есть (вероятность > 0.5), `0` — нет.

## Стек

- Python 3.13+, [uv](https://docs.astral.sh/uv/)
- FastAPI + uvicorn
- onnxruntime + numpy
- pre-commit (ruff, проверки файлов)

## Запуск

```bash
uv sync
uv run uvicorn main:app --reload
```

Сервис будет доступен на http://127.0.0.1:8000

## Эндпоинты

### `GET /` — приветствие (без авторизации)

```json
{"message": "Hello world"}
```

### `POST /predict` — предсказание (Basic Auth: `demo_user` / `demo_pass`)

Запрос:

```json
{
  "Pregnancies": 2,
  "Glucose": 140,
  "BMI": 35.5,
  "Age": 32
}
```

Ответ:

```json
{"prediction": 1}
```

Без авторизации или с неверным паролем эндпоинт возвращает `401 Unauthorized`.

## Проверка

- Swagger UI: http://127.0.0.1:8000/docs — нажми **Authorize**, введи `demo_user` / `demo_pass` и вызывай эндпоинты из браузера.

Или из PowerShell:

```powershell
$auth = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("demo_user:demo_pass"))

Invoke-RestMethod -Uri http://127.0.0.1:8000/predict -Method Post `
  -ContentType "application/json" -Headers @{Authorization = $auth} `
  -Body '{"Pregnancies": 2, "Glucose": 140, "BMI": 35.5, "Age": 32}'
```

## Структура

```
homework/
├── main.py               # FastAPI-приложение: эндпоинты, Basic Auth
├── schemas.py            # pydantic-модели запроса и ответа
├── infer.py              # вызов ONNX-модели
├── diabetes_model.onnx   # модель
└── pyproject.toml        # зависимости (uv)
```
