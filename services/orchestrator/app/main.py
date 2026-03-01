from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.metrics import router as metrics_router
from app.api.twilio import router as twilio_router
from app.api.websocket import router as ws_router
from app.core.logging import configure_logging

configure_logging()

app = FastAPI(title='AI Voice Debt Collection Orchestrator', version='1.0.0')
app.include_router(health_router)
app.include_router(metrics_router)
app.include_router(twilio_router)
app.include_router(ws_router)
