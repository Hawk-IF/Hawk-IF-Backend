from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from uvicorn import run
from sqladmin import Admin
from sqlmodel import Session
from sqlalchemy.exc import IntegrityError

from configs.settings import settings
from configs.setup import setup
from configs.database import engine
from configs.err_handler import global_integrity_error_handler

from api.account.admin import register_account_admin 
from api.organization.admin import register_organization_admin
from api.rooms.admin import register_rooms_admin

from api.account import routes as AccountRouting
from api.organization import routes as OrganizationRouting
from api.rooms import routes as RoomsRouting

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

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

admin = Admin(app, engine)

register_account_admin(admin)
register_organization_admin(admin)
register_rooms_admin(admin)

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
    
