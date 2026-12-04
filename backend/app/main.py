from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import get_settings

settings = get_settings()
app = FastAPI(
    title="Recon API",
    description="Northwind's policy-aware AI governance API.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list({settings.recon_frontend_origin, "http://localhost:5173", "http://127.0.0.1:5173"}),
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(router, prefix="/api")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.recon_api_host, port=settings.recon_api_port)
