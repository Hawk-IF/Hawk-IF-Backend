from fastapi.routing import APIRouter

router = APIRouter(
    tags=["Healthy"]
)

@router.get("/health")
def check_api_health():
    return {"status" : "healthy"}

