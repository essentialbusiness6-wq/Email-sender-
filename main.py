from fastapi import FastAPI
from api.contact import router as contact_router

app = FastAPI()

app.include_router(
    contact_router,
    prefix="/api/v1"
)
