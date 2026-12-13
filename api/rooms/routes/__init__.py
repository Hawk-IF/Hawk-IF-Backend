from fastapi import APIRouter

from api.rooms.routes.devices_routes import router as devices_router
from api.rooms.routes.rooms_routes import router as rooms_router

router = APIRouter(prefix="", tags=["Rooms Manager"])

router.include_router(rooms_router)
router.include_router(devices_router)