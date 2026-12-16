
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.medicine import router as medicine_router

app = FastAPI(
    title="MediFind AI",
    description="AI Medicine and Pharmacy Assistant",
    version="1.0.0"
)

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
