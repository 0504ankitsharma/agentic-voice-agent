from fastapi import FastAPI

from app.api.dialer import router as dialer_router
from app.core.logging import configure_logging

configure_logging()

app = FastAPI(title='Voice Dialer Service', version='1.0.0')
app.include_router(dialer_router)


@app.get('/health')
async def health() -> dict[str, str]:
    return {'status': 'ok'}
