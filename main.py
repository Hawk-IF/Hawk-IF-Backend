from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqladmin import Admin
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session
from uvicorn import run

from api.account import routes as AccountRouting
from api.admin.configure_admin import configure_admin
from api.organization import routes as OrganizationRouting
from api.rooms import models_events
from api.rooms import routes as RoomsRouting
from configs.database import engine
from configs.err_handler import global_integrity_error_handler
from configs.settings import settings
from configs.setup import setup


@asynccontextmanager
async def lifespan(app : FastAPI):
    session = Session(engine)
    
    setup(session)
    yield
    
    session.close()

app = FastAPI(
    debug=settings.DEBUG,
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.PROJECT_VERSION,
    lifespan=lifespan
)

configure_admin(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(AccountRouting.router)
app.include_router(OrganizationRouting.router)
app.include_router(RoomsRouting.router)

app.add_exception_handler(IntegrityError,global_integrity_error_handler)

if __name__ == "__main__" and settings.ENVIRONMENT == "development":
    
    run(
        "main:app",
        port=8000,
        reload=True,
        workers=1,
        timeout_graceful_shutdown=5
    )
    
