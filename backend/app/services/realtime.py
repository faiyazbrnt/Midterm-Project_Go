from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any

import httpx

from app.config import settings

COINGECKO_IDS = ("bitcoin", "ethereum")
COINGECKO_VS_CURRENCY = "usd"

_cache_lock = asyncio.Lock()
_cached_payload: dict[str, Any] | None = None
_cached_at: datetime | None = None


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _is_cache_valid() -> bool:
    if _cached_payload is None or _cached_at is None:
        return False
    age = (datetime.now(timezone.utc) - _cached_at).total_seconds()
    return age < settings.realtime_cache_ttl_seconds


def _build_fallback(message: str) -> dict[str, Any]:
    return {
        "bitcoin": {"usd": None},
        "ethereum": {"usd": None},
        "timestamp": _now_iso(),
        "message": message,
    }


async def _fetch_from_coingecko() -> dict[str, Any]:
    params = {
        "ids": ",".join(COINGECKO_IDS),
        "vs_currencies": COINGECKO_VS_CURRENCY,
    }

    timeout = httpx.Timeout(settings.coingecko_timeout_seconds)
    async with httpx.AsyncClient(base_url=settings.coingecko_base_url, timeout=timeout) as client:
        response = await client.get("/simple/price", params=params)
        response.raise_for_status()
        prices = response.json()

    payload: dict[str, Any] = {
        "bitcoin": {"usd": prices.get("bitcoin", {}).get("usd")},
        "ethereum": {"usd": prices.get("ethereum", {}).get("usd")},
        "timestamp": _now_iso(),
        "message": None,
    }
    return payload


async def get_realtime_crypto_prices(force_refresh: bool = False) -> dict[str, Any]:
    global _cached_payload, _cached_at

    async with _cache_lock:
        if not force_refresh and _is_cache_valid():
            return _cached_payload  # type: ignore[return-value]

    try:
        payload = await _fetch_from_coingecko()
    except httpx.TimeoutException:
        async with _cache_lock:
            if _cached_payload is not None:
                stale_payload = dict(_cached_payload)
                stale_payload["message"] = "CoinGecko timed out. Showing the latest cached prices."
                return stale_payload
        return _build_fallback("CoinGecko timed out and no cached prices are available yet.")
    except httpx.HTTPStatusError as exc:
        status_code = exc.response.status_code
        if status_code == 429:
            async with _cache_lock:
                if _cached_payload is not None:
                    stale_payload = dict(_cached_payload)
                    stale_payload["message"] = "CoinGecko rate limit reached. Showing cached prices."
                    return stale_payload
            return _build_fallback("CoinGecko rate limit reached and no cached prices are available yet.")

        async with _cache_lock:
            if _cached_payload is not None:
                stale_payload = dict(_cached_payload)
                stale_payload["message"] = f"CoinGecko returned HTTP {status_code}. Showing cached prices."
                return stale_payload
        return _build_fallback(f"CoinGecko returned HTTP {status_code} and no cached prices are available yet.")
    except httpx.RequestError:
        async with _cache_lock:
            if _cached_payload is not None:
                stale_payload = dict(_cached_payload)
                stale_payload["message"] = "CoinGecko is temporarily unavailable. Showing cached prices."
                return stale_payload
        return _build_fallback("CoinGecko is temporarily unavailable and no cached prices are available yet.")

    async with _cache_lock:
        _cached_payload = payload
        _cached_at = datetime.now(timezone.utc)
        return payload


async def stream_realtime_crypto_prices() -> None:
    """
    Keep the websocket feed lightweight by respecting the same cache cadence used by HTTP polling.
    """

    await get_realtime_crypto_prices(force_refresh=True)

