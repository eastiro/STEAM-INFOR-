"""Shared request handling for Steam Web API calls."""

import requests


class SteamError(Exception):
    """Safe to show to users without exposing the request URL."""


def steam_response(url, params):
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        payload = response.json()
        if isinstance(payload, dict) and isinstance(payload.get("response"), dict):
            return payload["response"]
    except requests.RequestException:
        pass
    raise SteamError("Steam 查询失败，请检查网络和 API 密钥，稍后再试。")
