# External-user usability pilot

[中文说明](README.zh.md)

**Status: closed and withdrawn on 2026-12-26 — 0 observed users, 0 attributable quotes.**
Recruitment has ended before any sessions took place. No external-user adoption
findings were produced. The empty data tables and protocol remain only as a
historical record of the proposed methodology; please do not send availability.

## Purpose

Test whether people other than the author can install and use
`bilibili-creator-mcp`. The pilot measures a concrete read-only workflow; it does
not ask participants to upload videos or share account credentials.

The original proposal sought **five external users** for 30-minute screen-shared
sessions. That recruitment is now closed; the workflow below is retained only to
document what was proposed.

## Who can join

You can participate if you:

- are not the project author and have not installed this repository before;
- already have Git, Python 3.10+, and an MCP-compatible client on your computer;
- can complete a session in English or Chinese while sharing your screen; and
- agree to the observation and publication terms below.

No Bilibili account, cookies, GPU, or paid service is required. You do not need
prior MCP experience. Friends and colleagues may join, but any existing
relationship with the author will be disclosed in aggregate in the report.

## Defined workflow

### Task 1 — setup and first use

Starting from the repository README, install and configure the MCP server. Then
ask your MCP client to use the server's actual tools—not a browser—to:

1. call `video_stats` for `BV17zUMzbEf3`; and
2. call `video_comments` for that same video.

A correct result includes the video title, view count, and the number of comments
returned. Zero is a valid API result.

### Task 2 — independent repeat

Without facilitator guidance, repeat both tool calls for `BV193CpzLEat` and state
the title, view count, and returned comment count.

The repeat counts as independent only when the participant completes it without
facilitator hints or taking control. Documentation remains available.

## What we record

- setup, first-workflow, independent-repeat, and total active time;
- every observed failure and recovery;
- facilitator interventions, including unsuccessful attempts;
- whether each task succeeded and whether the repeat was independent;
- operating system, MCP client, and prior MCP experience; and
- optional feedback quotes, published with a name or handle only after explicit
  permission.

Public data use participant IDs such as `P01`. Screen recording is optional and
not required. Do not paste cookies, tokens, private messages, or other secrets
into an issue, feedback form, or session note.

## Feedback and attribution

At the end, the facilitator asks what was hardest, what nearly stopped you, and
what you would change. A quote counts toward the three-quote checkpoint only if
you approve the exact wording and choose a public name or handle. You may decline
attribution or decline quotation entirely without affecting participation.

## Original recruitment route — closed

The [pilot recruitment issue](https://github.com/hanantaraf/bilibili-creator-mcp/issues/1)
is closed. Do not send availability or personal scheduling information. No
sessions, quotes, or adoption report will be created under this withdrawn pilot.

## Evidence and publication

- [Facilitator protocol](FACILITATOR_PROTOCOL.md)
- [Observation template](templates/observation.md)
- [Anonymized session data](data/sessions.csv)
- [Failure log](data/failures.csv)
- [Approved public quotes](data/quotes.csv)
- [Public usability fixes](data/fixes.csv)
- [Report a pilot usability issue](https://github.com/hanantaraf/bilibili-creator-mcp/issues/new?template=pilot-usability.md)

The final adoption report will be generated only after five observed external
sessions, three attributable quotes with publication permission, and at least
one publicly resolved usability issue from the pilot. The report will include
failures and non-completion, not only successful users.
