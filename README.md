# bilibili-creator-mcp

[![Glama](https://glama.ai/mcp/servers/hanantaraf/bilibili-creator-mcp/badges/score.svg)](https://glama.ai/mcp/servers/hanantaraf/bilibili-creator-mcp)

[English](#english) · [中文](#中文)

---

## English

**The first MCP server for Bilibili *creators* (UP主), not just consumers.**

Every existing Bilibili MCP server is read-only: search, stats, transcripts.
This one is built for people who *make* content — it lets any MCP-compatible
AI agent (Claude Desktop, Kimi, Cursor, …) check your channel analytics,
read your comments, and **publish videos** — including the upload flow that
none of the read-only servers implement.

Built and dogfooded on a real bilingual AI-education channel
(23 videos published through this exact code path).

**Case study:** [English](case-studies/bilibili-creator-mcp-en.md) · [中文](case-studies/bilibili-creator-mcp-zh.md)

### External-user pilot — closed

The proposed observed-user pilot was withdrawn on 2026-12-26 before any sessions.
No external-user adoption evidence was collected. The
[methodology and empty evidence files](pilot/README.md) remain for transparency;
recruitment is closed.

### Demo (57s)

https://github.com/hanantaraf/bilibili-creator-mcp/raw/main/video/p4_demo.mp4

### Tools

| Tool | What it does | Auth |
|---|---|---|
| `video_stats` | Views, likes, coins, favorites, shares for any video | none |
| `video_comments` | Read top-level comments on any video | none |
| `search_videos` | Search Bilibili (WBI-signed; may require cookies) | optional |
| `my_videos` | List your own uploads with per-video stats | cookies |
| `channel_summary` | Your channel: totals, followers, yesterday's deltas | cookies |
| `upload_video` | **Upload and publish a video, pure HTTP, no browser** | cookies |

### Install

```bash
git clone https://github.com/hanantaraf/bilibili-creator-mcp.git
cd bilibili-creator-mcp
pip install .
```

### Configure your client

Claude Desktop (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "bilibili-creator": {
      "command": "bilibili-creator-mcp",
      "env": {
        "SESSDATA": "…",
        "BILI_JCT": "…",
        "DEDEUSERID": "…"
      }
    }
  }
}
```

Get the three cookie values from bilibili.com → DevTools → Application →
Cookies. They never leave your machine except to bilibili.com itself.
Read-only tools work with no cookies at all.

### Notes & limits

- Non-full Bilibili members can publish **5 videos/day** (API error 21125).
  Pass the member quiz (转正答题) to lift it.
- A captcha (error 41096) means Bilibili wants one human check — solve it
  once in a browser, then retry.
- `search_videos` is risk-control gated for some clients; the server tells
  you plainly instead of crashing.
- This is a third-party tool, not affiliated with Bilibili. Respect the
  platform's terms and rate limits.

---

## 中文

**第一个面向 B 站创作者（UP主）的 MCP 服务器，而不只是给读者用的。**

现有的 Bilibili MCP 服务器全都是只读的：搜索、数据、字幕。
这一个是为做内容的人造的 —— 让任何兼容 MCP 的 AI agent
（Claude Desktop、Kimi、Cursor 等）查看你的频道数据、读评论、
并且**发布视频** —— 包括所有只读服务器都没有实现的上传流程。

本项目在一个真实的中英双语 AI 教程频道上开发并自用
（23 条视频全部通过这条代码路径发布）。

### 外部用户试点——已关闭

原定的观察式用户试点已于 2026-12-26 在任何会话开始前撤回，未收集外部用户采用证据。
[拟定方法与空证据文件](pilot/README.zh.md)仅为透明记录而保留；招募已结束。

### 演示视频（57 秒）

https://github.com/hanantaraf/bilibili-creator-mcp/raw/main/video/p4_demo.mp4

### 工具

| 工具 | 功能 | 鉴权 |
|---|---|---|
| `video_stats` | 任意视频的播放/点赞/投币/收藏/分享 | 无需 |
| `video_comments` | 读取视频评论 | 无需 |
| `search_videos` | 搜索视频（WBI 签名；可能需要登录 cookie） | 可选 |
| `my_videos` | 列出你自己的稿件和每条数据 | 需要 cookie |
| `channel_summary` | 频道总览：总量、粉丝、昨日增量 | 需要 cookie |
| `upload_video` | **纯 HTTP 上传并发布视频，无需浏览器** | 需要 cookie |

### 安装

```bash
git clone https://github.com/hanantaraf/bilibili-creator-mcp.git
cd bilibili-creator-mcp
pip install .
```

### 配置客户端

Claude Desktop（`~/Library/Application Support/Claude/claude_desktop_config.json`）：

```json
{
  "mcpServers": {
    "bilibili-creator": {
      "command": "bilibili-creator-mcp",
      "env": {
        "SESSDATA": "…",
        "BILI_JCT": "…",
        "DEDEUSERID": "…"
      }
    }
  }
}
```

三个 cookie 值从 bilibili.com → 开发者工具 → Application → Cookies 获取。
cookie 只发往 bilibili.com，不会离开你的电脑。只读工具完全不需要 cookie。

### 说明与限制

- 非正式会员每天只能投递 **5 个稿件**（错误码 21125），通过转正答题可解除。
- 出现验证码（错误码 41096）时，在浏览器里完成一次验证后重试即可。
- `search_videos` 对部分客户端有风控拦截；服务器会明确报错而不是崩溃。
- 本项目为第三方工具，与 Bilibili 官方无关。请遵守平台条款与频率限制。

## License

MIT
