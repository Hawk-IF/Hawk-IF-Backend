from fastapi import Request
from fastapi.routing import APIRouter

router = APIRouter()

@router.get("/health/")
def health_route():
    return {"status" : "health"}

@router.get("/")
def home_page(req : Request):
    return {
        "message" : "welcome to Hawk-if",
        "docs" : f"{req.url}docs"
    }
