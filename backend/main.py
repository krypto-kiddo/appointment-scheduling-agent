from fastapi import FastAPI
from backend.api.calendly import router as calendly_router

app = FastAPI(title="Mock Calendly API")

app.include_router(calendly_router, prefix="/api/calendly")
