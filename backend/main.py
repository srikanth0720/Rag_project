from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import ALLOWED_ORIGINS
from database import create_tables
from routes.auth import router as auth_router
from routes.documents import router as documents_router
from routes.chat import router as chat_router


@asynccontextmanager
async def lifespan(app):
    create_tables()  # creates the database tables the first time the app starts
    yield


app = FastAPI(title="Document Retrieval System", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,  # Set ALLOWED_ORIGINS in .env to your frontend URL before production.
    allow_credentials=False,  # Login uses a Bearer token header, not cookies.
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(documents_router, prefix="/api")
app.include_router(chat_router, prefix="/api")

@app.get("/")
def home():
    return {"message": "Document Retrieval System API is running"}
