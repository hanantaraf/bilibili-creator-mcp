"""Bilibili public API client — no auth needed for stats/search/comments."""
from __future__ import annotations

import httpx

BASE = "https://api.bilibili.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Referer": "https://www.bilibili.com",
}


class BilibiliError(Exception):
    pass


class _Session:
    """Async context manager: client pre-warmed with Bilibili's device
    cookie (buvid3) — bare requests get a 412 from risk control without it.
    If SESSDATA/BILI_JCT/DEDEUSERID are in the environment they're sent too;
    search is interstitial-gated for anonymous clients, so cookies help."""
    async def __aenter__(self) -> httpx.AsyncClient:
        import os
        cookies = {k: os.environ[k2] for k, k2 in
                   (("SESSDATA", "SESSDATA"), ("bili_jct", "BILI_JCT"),
                    ("DedeUserID", "DEDEUSERID")) if os.environ.get(k2)}
        self.c = httpx.AsyncClient(headers=HEADERS, timeout=20,
                                   follow_redirects=True, cookies=cookies)
        await self.c.get("https://www.bilibili.com")  # sets buvid3 via Set-Cookie
        return self.c

    async def __aexit__(self, *exc):
        await self.c.aclose()


async def video_stats(bvid: str) -> dict:
    """Views, likes, coins, favorites, shares, comments for one video."""
    async with _Session() as c:
        r = await c.get(f"{BASE}/x/web-interface/view", params={"bvid": bvid})
        j = r.json()
    if j.get("code") != 0:
        raise BilibiliError(f"video_stats {bvid}: code={j.get('code')} {j.get('message')}")
    d = j["data"]
    s = d["stat"]
    return {
        "bvid": bvid,
        "title": d["title"],
        "owner": d["owner"]["name"],
        "published": d["pubdate"],
        "duration_s": d["duration"],
        "views": s["view"], "danmaku": s["danmaku"], "comments": s["reply"],
        "likes": s["like"], "coins": s["coin"], "favorites": s["favorite"],
        "shares": s["share"],
    }


async def search_videos(keyword: str, page: int = 1, order: str = "pubdate") -> dict:
    """Search videos. order: pubdate|click|stow (newest|views|favorites)."""
    async with _Session() as c:
        from . import wbi
        params = await wbi.sign(c, {"keyword": keyword, "search_type": "video",
                                    "page": page, "order": order})
        r = await c.get(f"{BASE}/x/web-interface/search/type", params=params)
        ct = r.headers.get("content-type", "")
        if "json" not in ct:
            raise BilibiliError(
                "search is risk-control gated for this client (returned an "
                "interstitial page). Try again with SESSDATA/BILI_JCT/"
                "DEDEUSERID set from a logged-in session, or use "
                "bilibili.com search in a browser.")
        j = r.json()
    if j.get("code") != 0:
        raise BilibiliError(f"search {keyword!r}: code={j.get('code')} {j.get('message')}")
    items = [
        {"bvid": v["bvid"], "title": v["title"].replace('<em class="keyword">', "").replace("</em>", ""),
         "author": v["author"], "views": v["play"], "published": v["pubdate"],
         "duration": v["duration"]}
        for v in (j["data"].get("result") or [])
    ]
    return {"keyword": keyword, "count": len(items), "videos": items}


async def video_comments(bvid: str, page: int = 1) -> dict:
    """Top-level comments on a video (resolves bvid -> aid first)."""
    async with _Session() as c:
        r = await c.get(f"{BASE}/x/web-interface/view", params={"bvid": bvid})
        aid = r.json()["data"]["aid"]
        r = await c.get(f"{BASE}/x/v2/reply", params={"type": 1, "oid": aid, "pn": page})
        j = r.json()
    if j.get("code") != 0:
        raise BilibiliError(f"comments {bvid}: code={j.get('code')} {j.get('message')}")
    replies = j["data"].get("replies") or []
    return {
        "bvid": bvid,
        "count": len(replies),
        "comments": [{"user": m["member"]["uname"], "text": m["content"]["message"],
                      "likes": m["like"]} for m in replies],
    }
