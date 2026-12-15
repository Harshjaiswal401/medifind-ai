
from fastapi import FastAPI
from backend.app.medicine import router as medicine_router

app = FastAPI(
    title="MediFind AI",
    description="AI Medicine and Pharmacy Assistant",
    version="1.0.0"
)

app.include_router(
    medicine_router,
    prefix="/medicines",
    tags=["Medicine Upload"]
)

@app.get("/")
def home():
    return {
        "message": "Welcome to MediFind AI!",
        "status": "Backend is running"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}