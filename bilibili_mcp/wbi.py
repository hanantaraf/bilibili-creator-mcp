"""WBI request signing — required by several Bilibili endpoints (search,
comments, space data) since 2024. Anonymous-friendly: keys come from the
public nav endpoint, no login needed."""
from __future__ import annotations

import hashlib
import time
import urllib.parse

import httpx

MIXIN_KEY_ENC_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35,
    27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13,
    37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4,
    22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36, 20, 34, 44, 52,
]

_cache: dict = {"key": None, "ts": 0.0}


async def _mixin_key(c: httpx.AsyncClient) -> str:
    if _cache["key"] and time.time() - _cache["ts"] < 3600:
        return _cache["key"]
    r = await c.get("https://api.bilibili.com/x/web-interface/nav")
    wbi = r.json()["data"]["wbi_img"]
    img_key = wbi["img_url"].rsplit("/", 1)[-1].split(".")[0]
    sub_key = wbi["sub_url"].rsplit("/", 1)[-1].split(".")[0]
    raw = img_key + sub_key
    key = "".join(raw[i] for i in MIXIN_KEY_ENC_TAB)[:32]
    _cache.update(key=key, ts=time.time())
    return key


async def sign(c: httpx.AsyncClient, params: dict) -> dict:
    """Return params with wts + w_rid added."""
    key = await _mixin_key(c)
    p = {k: v for k, v in params.items()}
    p["wts"] = int(time.time())
    query = urllib.parse.urlencode(
        sorted(p.items()),
        safe="",  # RFC3986; Bilibili also filters !'()* from values
    )
    # strip characters Bilibili excludes from signing
    query = "".join(ch for ch in query if ch not in "!'()*")
    p["w_rid"] = hashlib.md5((query + key).encode()).hexdigest()
    return p
