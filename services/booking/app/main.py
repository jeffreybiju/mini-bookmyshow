from fastapi import FastAPI
from app.router import router

app = FastAPI(title="Booking Microservice")
app.include_router(router)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "booking"}