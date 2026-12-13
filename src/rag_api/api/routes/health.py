from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["document"])

@router.get("/")
async def health() -> dict[str, str] :
    print("Server is healthy")
    return {"status" : "ok"}