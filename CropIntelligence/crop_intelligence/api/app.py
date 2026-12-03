from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import router

def create_app() -> FastAPI:
    """Creates standalone FastAPI microservice for Crop Intelligence."""
    app = FastAPI(
        title="Crop Intelligence Microservice",
        description=(
            "Agro-Hydrological Decision Support & Regional Crop Suitability Evaluation "
            "for Watershed Intelligence Platforms."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(router, prefix="/api/v1")
    return app

app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("crop_intelligence.api.app:app", host="0.0.0.0", port=8001, reload=True)
