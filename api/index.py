from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .routes import auth, appointments, consultations, patients, feedbacks, dashboard

app = FastAPI(
    title="Varam Homeopathic Clinic API",
    description="REST API for Varam Homeopathic Clinic - Dr. M. Gomathi BHMS",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,  # Set to False to allow "*" origins
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router, prefix="/api")
app.include_router(appointments.router, prefix="/api")
app.include_router(consultations.router, prefix="/api")
app.include_router(patients.router, prefix="/api")
app.include_router(feedbacks.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")


@app.get("/api")
async def root():
    return {
        "name": "Varam Homeopathic Clinic API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/api/docs",
    }


@app.get("/api/health")
async def health():
    return {"status": "healthy"}
