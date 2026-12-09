from fastapi import FastAPI
from app.common.enums import ApiTag
from app.common.constants import APP_NAME, APP_VERSION, APP_DESCRIPTION, API_PREFIX
from app.schemas.vms import SuccessResponse
from app.common.exceptions import register_exception_handlers
from app.core.rate_limiter import limiter
from app.routers import api_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title = APP_NAME,
    version = APP_VERSION,
    description = APP_DESCRIPTION
)

# Configure CORS before or right after mounting routes
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter

register_exception_handlers(app)

app.include_router(api_router, prefix = API_PREFIX)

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