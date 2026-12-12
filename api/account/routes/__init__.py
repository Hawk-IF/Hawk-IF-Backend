from fastapi import APIRouter

from api.account.routes.oauth_routes import router as oauth_routes
from api.account.routes.token_routes import router as token_routes
from api.account.routes.user_routes import router as user_routes

router = APIRouter(prefix="", tags=["Account"])

router.include_router(user_routes)
router.include_router(token_routes)
router.include_router(oauth_routes)