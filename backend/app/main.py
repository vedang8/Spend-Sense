from fastapi import FastAPI
from app.common.enums import ApiTag
from app.common.constants import APP_NAME, APP_VERSION, APP_DESCRIPTION
from app.schemas.vms import SuccessResponse
from app.common.exceptions import register_exception_handlers
from app.core.rate_limiter import limiter

app = FastAPI(
    title = APP_NAME,
    version = APP_VERSION,
    description = APP_DESCRIPTION
)

app.state.limiter = limiter

register_exception_handlers(app)

@app.get(
    "/health", 
    tags = [ApiTag.HEALTH],
    response_model = SuccessResponse[dict[str, str]]
)
async def health_check() -> SuccessResponse[dict[str, str]]:
    return SuccessResponse(
        message = "API is healthy",
        data = {"status": "healthy"}
    )