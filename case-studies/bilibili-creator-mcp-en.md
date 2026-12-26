# Bilibili Creator MCP Server

[中文版本](bilibili-creator-mcp-zh.md) · [Project repository](../../README.md) · [57-second demo](../../video/p4_demo.mp4)

**Open-source tooling · China platform ecosystem · Creator workflows**

## Executive summary

Built a Python MCP server that lets compatible AI agents inspect Bilibili creator analytics and comments, search videos, and publish uploads through a pure-HTTP flow. Dogfooded it on the author's real bilingual AI-education channel.

## Problem

The reviewed Bilibili MCP options focused on consumption—search, statistics, and transcripts—rather than creator operations. This project addressed the missing creator-side workflow while documenting authentication, rate limits, and platform risk-control behavior.

## What I built

- Six MCP tools: video stats, comments, search, own-video listing, channel summary, and video upload/publish.
- An upload path using Upos multipart publishing and WBI signing, with local cookie-based credentials and documented human-verification and daily-limit errors.
- English–Chinese documentation, a 57-second demonstration, and a listing submission to `awesome-mcp-servers`.

## Evidence

| Artifact | Observed result | Why it matters |
|---|---|---|
| Creator tool surface | Six working MCP tools spanning public read operations, authenticated channel operations, and publishing. | Connects agent interfaces to concrete creator jobs. |
| Real dogfooding | 23 videos on the author's own bilingual AI channel published through this code path. | Evidence of real self-use, not only a mocked API example. |
| Developer experience | Install/configuration guide, English–Chinese docs, explicit failure modes, and a short demonstration. | Shows onboarding and platform-boundary communication. |
| Ecosystem submission | [PR #24486](https://github.com/punkpeye/awesome-mcp-servers/pull/24486) was open at the 26 December 2026 evidence snapshot. | Visible upstream participation; no merged-status overclaim. |

## Role relevance

Direct evidence for China-facing developer tooling, API integration, MCP development, bilingual documentation, creator workflows, and product feedback grounded in personal platform operations.

## Limits

This is a third-party, single-user-oriented tool, not an official Bilibili product or multi-tenant service. Twenty-three self-published videos prove dogfooding, not external adoption. The upstream PR remains separate from project usage evidence.

## Direct evidence

- [Source, tools, installation, and limits](../../README.md)
- [57-second creator-workflow demonstration](../../video/p4_demo.mp4)
- [awesome-mcp-servers PR #24486—submitted, open at evidence snapshot](https://github.com/punkpeye/awesome-mcp-servers/pull/24486)
