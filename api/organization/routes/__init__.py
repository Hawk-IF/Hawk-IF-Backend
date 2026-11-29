from fastapi import APIRouter

from api.organization.routes.campuses import router as campuses_router
from api.organization.routes.floors import router as floors_router
from api.organization.routes.institutions import router as institutions_router
from api.organization.routes.sections import router as sections_router

router = APIRouter(prefix="/organization", tags=["Organization"])

router.include_router(institutions_router)
router.include_router(campuses_router)
router.include_router(sections_router)
router.include_router(floors_router)
