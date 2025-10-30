from datetime import datetime, timezone
from typing import Optional

import httpx

from src.utils.retry import retry


# Configurable external provider (for now, a placeholder that clients can override).
_DEFAULT_PROVIDER = "https://example.com/env"


@retry(max_attempts=4, initial_backoff=0.2)
def _fetch_env_from_provider(location: str, provider_url: str = _DEFAULT_PROVIDER) -> dict:
    """Fetch environment data synchronously from a provider URL.

    The provider is expected to return JSON containing at least `aqi` and optionally other
    fields. This function raises on network errors or non-2xx responses so callers can retry.
    """
    params = {"location": location}
    with httpx.Client(timeout=5.0) as client:
        resp = client.get(provider_url, params=params)
        resp.raise_for_status()
        data = resp.json()
    # Normalize and return a minimal dict
    ts = data.get("ts") or datetime.now(timezone.utc).isoformat()
    return {"ts": ts, "aqi": int(data.get("aqi", 0)), "raw": data}


def get_latest_environment(location: str, provider_url: Optional[str] = None) -> Optional[dict]:
    """Fetch latest environment reading for `location` with retry.

    Returns a dict with at least `ts` and `aqi` keys, or None if unavailable.
    """
    try:
        url = provider_url or _DEFAULT_PROVIDER
        return _fetch_env_from_provider(location, url)
    except (httpx.RequestError, httpx.HTTPStatusError) as e:
        # In production, log exception and return None or raise a domain-specific error.
        return None
