from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import organizations, buildings, activities

app = FastAPI(
    title="Organizations Directory API",
    description="REST API для справочника Организаций, Зданий и Деятельности",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(organizations.router, prefix="/api/v1", tags=["Organizations"])
app.include_router(buildings.router, prefix="/api/v1", tags=["Buildings"])
app.include_router(activities.router, prefix="/api/v1", tags=["Activities"])


@app.get("/")
def root():
    return {
        "message": "Organizations Directory API",
        "docs": "/docs",
        "redoc": "/redoc"
    }
