from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.models.schemas import RealtimeCryptoResponse
from app.services.realtime import get_realtime_crypto_prices
from app.config import settings

router = APIRouter(prefix="/realtime", tags=["realtime"])
ws_router = APIRouter(prefix="/ws", tags=["realtime"])


@router.get("/crypto", response_model=RealtimeCryptoResponse)
async def realtime_crypto() -> dict:
    return await get_realtime_crypto_prices()


@ws_router.websocket("/crypto")
async def websocket_crypto(websocket: WebSocket) -> None:
    await websocket.accept()

    try:
        while True:
            payload = await get_realtime_crypto_prices(force_refresh=True)
            await websocket.send_json(payload)
            await asyncio.sleep(settings.realtime_poll_interval_seconds)
    except WebSocketDisconnect:
        return
    except RuntimeError:
        # The connection can be closed by the client or server during deployment restarts.
        return
