from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.summary import router as summary_router
from routes.model_a import router as model_a_router
from routes.model_b import router as model_b_router
from routes.chatbot import router as chatbot_router
from routes.model_c import router as model_c_router


# Initialize FastAPI application
app = FastAPI(
    title="PCOS Care AI",
    description=(
        "Explainable AI-powered PCOS "
        "Screening System"
    ),
    version="1.0.0"
)


# Allow React frontend to access backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)


# Register routers
app.include_router(model_a_router)
app.include_router(model_b_router)
app.include_router(chatbot_router)
app.include_router(summary_router)
app.include_router(model_c_router)
# Home endpoint
@app.get("/")
def home():

    return {
        "application": "PCOS Care AI",
        "status": "Backend is running",
        "version": "1.0.0",
        "modules": [
            "Symptom-based screening",
            "Clinical-based screening",
            "SHAP Explainability"
        ],
        "disclaimer": (
            "Experimental screening system. "
            "Not a medical diagnosis."
        )
    }


# Health check
@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }