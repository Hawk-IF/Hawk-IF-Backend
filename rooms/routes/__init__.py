from fastapi import APIRouter

from rooms.routes.devices_routes import router as devices_router
from rooms.routes.rooms_routes import router as rooms_router

router = APIRouter(prefix="", tags=["Rooms Manger"])

router.include_router(rooms_router)
router.include_router(devices_router)