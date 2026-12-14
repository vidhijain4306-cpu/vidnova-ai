from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import annotate, datasets, health
from app.core.config import settings

app = FastAPI(title=settings.app_name)
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_url],
                   allow_methods=["*"], allow_headers=["*"])
for module in (health, datasets, annotate):
    app.include_router(module.router)
