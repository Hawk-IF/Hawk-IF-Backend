from fastapi.routing import APIRouter

router = APIRouter()

@router.get("/health/")
def health_route():
    return {"status" : "health"}