from datetime import timedelta

from fastapi_jwt import JwtAccessBearer

from config import get_setting

settings = get_setting()

access_security = JwtAccessBearer(
    secret_key=settings.secret_key,
    algorithm=settings.algorithm,
    access_expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
)
