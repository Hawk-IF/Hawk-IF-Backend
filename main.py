from fastapi import FastAPI
from contextlib import asynccontextmanager
from uvicorn import run

from configs.settings import settings

@asynccontextmanager
async def lifespan(app : FastAPI):
    yield

app = FastAPI(
    debug=settings.DEBUG,
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.PROJECT_VERSION,
    lifespan=lifespan
)

if __name__ == "__main__" and settings.ENVIRONMENT == "development":
    run(
        "main:app",
        port=8000,
        reload=True,
        workers=1
    )