from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import router as api_router
from app.auth import router as auth_router
from app.seed import seed_events

app = FastAPI(
    title="Mini-BookMyShow API",
    description="Seat Booking System with Atomic Concurrency Control",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db_client():
    await seed_events()

app.include_router(auth_router)
app.include_router(api_router)
@app.get("/")
async def root():
    return {"message": "Mini-BookMyShow API is live!"}