from fastapi import FastAPI
from rag_api.api.routes.documents import router as documents_router
from rag_api.api.routes.health import router as health_router

app = FastAPI(title="Multi Tenant RAG", version="0.1.0",)

app.include_router(documents_router)
app.include_router(health_router)