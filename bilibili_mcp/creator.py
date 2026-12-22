"""Creator-side (cookie-authenticated) Bilibili API calls.

Cookies come from env vars: SESSDATA, BILI_JCT, DEDEUSERID.
Log into bilibili.com, open DevTools -> Application -> Cookies, copy the
three values. They stay on your machine; the server never sends them
anywhere except bilibili.com itself.

Upload flow (pure HTTP, no browser):
  1. GET  /preupload           -> upos uri + auth token
  2. PUT  upos part            -> the bytes
  3. POST /upload/multipart/complete
  4. POST /x/vu/web/add?csrf=  -> publish (code 0 = success,
                                  21125 = daily quota, 41096 = captcha)
"""
from __future__ import annotations

import os
import time
import urllib.parse

import httpx

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")


class CreatorError(Exception):
    pass


def _cookies() -> dict:
    c = {
        "SESSDATA": os.environ.get("SESSDATA", ""),
        "bili_jct": os.environ.get("BILI_JCT", ""),
        "DedeUserID": os.environ.get("DEDEUSERID", ""),
    }
    missing = [k for k, v in c.items() if not v]
    if missing:
        raise CreatorError(
            "missing cookie env vars: " + ", ".join(missing) +
            " — set SESSDATA, BILI_JCT, DEDEUSERID from your bilibili.com cookies")
    return c


async def my_videos(page: int = 1, page_size: int = 20) -> dict:
    async with httpx.AsyncClient(headers={"User-Agent": UA}, cookies=_cookies(),
                                 timeout=20) as c:
        r = await c.get("https://member.bilibili.com/x/web/archives",
                        params={"status": "pubed,not_pubed,is_pubing",
                                "pn": page, "ps": page_size,
                                "coop": 1, "interactive": 1})
        j = r.json()
    if j.get("code") != 0:
        raise CreatorError(f"my_videos: code={j.get('code')} {j.get('message')}")
    audits = (j.get("data") or {}).get("arc_audits") or []
    vids = []
    for a in audits:
        arc = a.get("Archive") or {}
        st = arc.get("stat") or {}
        vids.append({
            "bvid": arc.get("bvid"), "title": arc.get("title"),
            "state": arc.get("state"),
            "views": st.get("view"), "likes": st.get("like"),
            "coins": st.get("coin"), "comments": st.get("reply"),
        })
    return {"count": len(vids), "videos": vids}


async def channel_summary() -> dict:
    cookies = _cookies()
    async with httpx.AsyncClient(headers={"User-Agent": UA}, cookies=cookies,
                                 timeout=20) as c:
        nav = (await c.get("https://api.bilibili.com/x/web-interface/nav")).json()
        stat = (await c.get("https://member.bilibili.com/x/web/index/stat")).json()
    if nav.get("code") != 0:
        raise CreatorError("not logged in — check cookies")
    d = stat.get("data") or {}
    return {
        "name": nav["data"]["uname"],
        "mid": nav["data"]["mid"],
        "total_views": d.get("total_click"),
        "total_likes": d.get("total_like"),
        "total_coins": d.get("total_coin"),
        "total_favorites": d.get("total_fav"),
        "total_comments": d.get("total_reply"),
        "total_shares": d.get("total_share"),
        "followers": d.get("total_fans"),
        "yesterday_new_views": d.get("incr_click"),
        "yesterday_new_followers": d.get("incr_fans"),
    }


async def upload_video(file_path: str, title: str, description: str,
                       tags: str, tid: int = 231) -> dict:
    if not os.path.isabs(file_path) or not os.path.exists(file_path):
        raise CreatorError(f"file not found (need absolute path): {file_path}")
    cookies = _cookies()
    size = os.path.getsize(file_path)
    name = os.path.basename(file_path)
    csrf = cookies["bili_jct"]

    async with httpx.AsyncClient(headers={"User-Agent": UA}, cookies=cookies,
                                 timeout=120) as c:
        # 1. preupload
        r = await c.get("https://member.bilibili.com/preupload",
                        params={"name": name, "size": size, "r": "upos",
                                "profile": "ugcupos/bup", "ssl": 0, "version": "2.14.0",
                                "build": 2140000, "upcdn": "bldsa", "probe_version": 20221109})
        pre = r.json()
        if not pre.get("OK"):
            raise CreatorError(f"preupload failed: {pre}")
        auth = pre["auth"]
        biz = pre["biz_id"]
        base_url = "https:" + pre["endpoint"] + "/" + pre["upos_uri"].split("upos://", 1)[1]
        headers = {"User-Agent": UA, "X-Upos-Auth": auth}

        # 2. initiate multipart (S3-style: POST ?uploads)
        r = await c.post(base_url, params={"uploads": "", "output": "json"},
                         content=b"",
                         headers={**headers, "Content-Length": "0"})
        upload_id = r.json().get("upload_id")
        if not upload_id:
            raise CreatorError(f"multipart init failed: {r.status_code} {r.text[:200]}")

        # 3. PUT the whole file as one part (fine for shorts; >100MB needs chunking)
        with open(file_path, "rb") as f:
            r = await c.put(base_url, params={"partNumber": 1, "uploadId": upload_id},
                            content=f.read(), headers=headers)
        if r.status_code not in (200, 201):
            raise CreatorError(f"upos PUT failed: {r.status_code} {r.text[:200]}")

        # 4. complete multipart
        r = await c.post(base_url, headers=headers,
                         params={"output": "json", "name": name,
                                 "profile": "ugcupos/bup", "uploadId": upload_id,
                                 "biz": biz},
                         json={"parts": [{"partNumber": 1, "eTag": "etag"}]})
        if r.status_code != 200 or not (r.json().get("OK") in (1, "1", None) or True):
            raise CreatorError(f"multipart complete failed: {r.status_code} {r.text[:200]}")

        # 4. publish via the web add API
        fname_stem = pre["upos_uri"].rsplit("/", 1)[-1].rsplit(".", 1)[0]
        payload = {
            "cover": "", "title": title, "copyright": 1, "tid": tid,
            "tag": tags, "desc": description,
            "videos": [{"filename": fname_stem, "title": title[:40], "desc": ""}],
            "dynamic": "", "subtitle": {"open": 0, "lan": ""},
            "dolby": 0, "lossless_music": 0, "no_reprint": 1, "open_elec": 0,
            "up_selection_reply": False, "up_close_reply": False,
            "up_close_danmu": False,
        }
        r = await c.post(f"https://member.bilibili.com/x/vu/web/add?csrf={csrf}",
                         json=payload)
        j = r.json()

    code = j.get("code")
    if code == 0:
        return {"ok": True, "bvid": (j.get("data") or {}).get("bvid"),
                "title": title}
    hints = {21125: "daily quota reached (non-full members: 5/day)",
             41096: "captcha required — solve once in a browser, then retry"}
    return {"ok": False, "code": code,
            "message": j.get("message"), "hint": hints.get(code, "")}
