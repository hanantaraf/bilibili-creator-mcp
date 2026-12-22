"""bilibili-creator-mcp — MCP server for Bilibili creators (UP主).

Tools for analytics, comment management, and publishing — the first
creator-side (not consumer-side) Bilibili MCP server.

Auth: read-only public tools need nothing. Creator tools (my_videos,
upload, comment management) need your cookies: set SESSDATA, BILI_JCT,
and DEDEUSERID in the environment (log into bilibili.com, copy from
DevTools -> Application -> Cookies). Never committed anywhere.
"""
from __future__ import annotations

import json
import os

from mcp.server.fastmcp import FastMCP

from . import client

mcp = FastMCP("bilibili-creator")


# ---------- public, no auth ----------

@mcp.tool()
async def video_stats(bvid: str) -> str:
    """Views, likes, coins, favorites, shares, comment count for one video.
    bvid looks like 'BV17zUMzbEf3' (from the video URL)."""
    return json.dumps(await client.video_stats(bvid), ensure_ascii=False, indent=1)


@mcp.tool()
async def search_videos(keyword: str, page: int = 1, order: str = "pubdate") -> str:
    """Search Bilibili videos. order: pubdate (newest), click (views),
    stow (favorites)."""
    return json.dumps(await client.search_videos(keyword, page, order),
                      ensure_ascii=False, indent=1)


@mcp.tool()
async def video_comments(bvid: str, page: int = 1) -> str:
    """Read top-level comments on a video."""
    return json.dumps(await client.video_comments(bvid, page),
                      ensure_ascii=False, indent=1)


# ---------- creator tools (cookie auth) ----------

@mcp.tool()
async def my_videos(page: int = 1, page_size: int = 20) -> str:
    """List YOUR uploaded videos with stats. Requires SESSDATA/BILI_JCT/
    DEDEUSERID env vars."""
    from . import creator
    return json.dumps(await creator.my_videos(page, page_size),
                      ensure_ascii=False, indent=1)


@mcp.tool()
async def channel_summary() -> str:
    """Your channel at a glance: video count, total views, likes, followers.
    Requires cookie env vars."""
    from . import creator
    return json.dumps(await creator.channel_summary(), ensure_ascii=False, indent=1)


@mcp.tool()
async def upload_video(file_path: str, title: str, description: str,
                       tags: str, tid: int = 231) -> str:
    """Upload and publish a video to YOUR channel. file_path must be an
    absolute path. tags: comma-separated. tid 231 = 科技-计算机技术.
    Requires cookie env vars. Subject to Bilibili daily quota for
    non-full members (5/day)."""
    from . import creator
    return json.dumps(await creator.upload_video(file_path, title, description,
                                                 tags, tid),
                      ensure_ascii=False, indent=1)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
