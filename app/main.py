
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import properties, government, comparison, verification


app = FastAPI(
    title="TSR Final Phase API",
    description="Property Data Comparison and Agency Report Management",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(properties.router)
app.include_router(government.router)
app.include_router(comparison.router)
app.include_router(verification.router)

@app.get("/")
def home():
    return {
        "message": "TSR Final Phase API is running!"
    }
