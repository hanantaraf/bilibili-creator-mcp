#!/usr/bin/env python3
"""Validate real pilot evidence and generate the public adoption report.

The generator intentionally refuses to write a report before all checkpoints
are met. It uses only the CSV records under pilot/data/.
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

PILOT_DIR = Path(__file__).resolve().parent
DATA_DIR = PILOT_DIR / "data"
REPORT_PATH = PILOT_DIR / "ADOPTION_REPORT.md"


def read_rows(name: str) -> list[dict[str, str]]:
    with (DATA_DIR / name).open(newline="", encoding="utf-8-sig") as handle:
        return [
            {key: (value or "").strip() for key, value in row.items()}
            for row in csv.DictReader(handle)
        ]


def is_yes(value: str) -> bool:
    return value.lower() == "yes"


def parse_time(value: str, field: str, participant: str) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{participant}: invalid {field}: {value!r}") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{participant}: {field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def seconds_between(start: datetime | None, end: datetime | None) -> int | None:
    if start is None or end is None:
        return None
    seconds = int((end - start).total_seconds())
    if seconds < 0:
        raise ValueError("event timestamps are out of order")
    return seconds


def validate_sessions(rows: list[dict[str, str]], failure_rows: list[dict[str, str]]) -> list[dict]:
    observed = []
    seen = set()
    failures_by_participant = Counter(row["participant_id"] for row in failure_rows)

    for row in rows:
        participant = row["participant_id"]
        if not participant:
            raise ValueError("session row without participant_id")
        if participant in seen:
            raise ValueError(f"duplicate participant_id: {participant}")
        seen.add(participant)
        if not is_yes(row["observation_complete"]):
            continue

        start = parse_time(row["start_at_utc"], "start_at_utc", participant)
        ready = parse_time(row["mcp_ready_at_utc"], "mcp_ready_at_utc", participant)
        first = parse_time(row["first_complete_at_utc"], "first_complete_at_utc", participant)
        repeat = parse_time(row["repeat_complete_at_utc"], "repeat_complete_at_utc", participant)
        end = parse_time(row["end_at_utc"], "end_at_utc", participant)
        if start is None or end is None:
            raise ValueError(f"{participant}: observed session requires start and end timestamps")
        if start > end:
            raise ValueError(f"{participant}: end precedes start")

        first_success = is_yes(row["first_workflow_success"])
        repeat_success = is_yes(row["independent_repeat_success"])
        if first_success and (ready is None or first is None):
            raise ValueError(f"{participant}: successful Task 1 requires ready and completion timestamps")
        if repeat_success and (first is None or repeat is None):
            raise ValueError(f"{participant}: independent success requires Task 1 and repeat timestamps")
        for earlier, later in ((start, ready), (ready, first), (first, repeat), (repeat, end)):
            if earlier and later and earlier > later:
                raise ValueError(f"{participant}: event timestamps are out of order")

        assists = int(row["facilitator_assists"])
        failure_count = int(row["failure_count"])
        if assists < 0 or failure_count < 0:
            raise ValueError(f"{participant}: assists and failures cannot be negative")
        if repeat_success and assists != 0:
            # The session total includes Task 1 help, so use the outcome text to
            # require an explicit A0 declaration for the independent phase.
            if "repeat_A0" not in row["notes"].split():
                raise ValueError(f"{participant}: independent success requires repeat_A0 in notes")
        if failure_count != failures_by_participant[participant]:
            raise ValueError(
                f"{participant}: failure_count={failure_count} but failure log has "
                f"{failures_by_participant[participant]} row(s)"
            )

        observed.append({
            **row,
            "setup_seconds": seconds_between(start, ready),
            "first_seconds": seconds_between(ready, first),
            "repeat_seconds": seconds_between(first, repeat),
            "total_seconds": seconds_between(start, end),
            "first_success": first_success,
            "repeat_success": repeat_success,
        })
    return observed


def approved_quotes(rows: list[dict[str, str]], observed_ids: set[str]) -> list[dict[str, str]]:
    approved = []
    for row in rows:
        if not is_yes(row["permission_to_publish"]):
            continue
        attribution = row["attribution"]
        if not attribution or attribution.lower() in {"anonymous", "anon", "匿名"}:
            continue
        if not row["exact_quote"] or not row["permission_granted_date"]:
            raise ValueError(f"{row['participant_id']}: approved quote lacks wording or permission date")
        if row["participant_id"] not in observed_ids:
            raise ValueError(f"{row['participant_id']}: quote is not linked to an observed session")
        approved.append(row)
    return approved


def published_fixes(rows: list[dict[str, str]], observed_ids: set[str]) -> list[dict[str, str]]:
    fixes = []
    for row in rows:
        if row["status"].lower() != "published":
            continue
        participants = {p for p in row["participant_ids"].split(";") if p}
        if not participants or not participants.issubset(observed_ids):
            raise ValueError(f"published fix lacks a valid observed participant: {row['issue_url']}")
        if not row["issue_url"].startswith("https://") or not row["fix_url"].startswith("https://"):
            raise ValueError("published fixes require public HTTPS issue and fix URLs")
        fixes.append(row)
    return fixes


def med(values: list[int | None]) -> str:
    present = [value for value in values if value is not None]
    return f"{statistics.median(present):.0f} s (n={len(present)})" if present else "Not available"


def cell(value: object) -> str:
    return str(value if value not in (None, "") else "—").replace("|", "\\|").replace("\n", " ")


def render_report(sessions: list[dict], failures: list[dict[str, str]],
                  quotes: list[dict[str, str]], fixes: list[dict[str, str]]) -> str:
    first_successes = sum(s["first_success"] for s in sessions)
    repeat_successes = sum(s["repeat_success"] for s in sessions)
    total_failures = sum(int(s["failure_count"]) for s in sessions)
    dates = sorted(s["session_date_utc"] for s in sessions)
    relationships = Counter(s["relationship"] or "not recorded" for s in sessions)
    generated = datetime.now(timezone.utc).date().isoformat()

    lines = [
        "# External-user adoption report: Bilibili Creator MCP",
        "",
        f"Generated: {generated} from the linked anonymized evidence tables.",
        "",
        "## Checkpoint",
        "",
        f"- **{len(sessions)} observed external users**",
        f"- **{len(quotes)} attributable quotes with publication permission**",
        f"- **{len(fixes)} publicly resolved pilot usability issue(s)**",
        "",
        "## Executive summary",
        "",
        f"Between {dates[0]} and {dates[-1]}, {len(sessions)} external participants "
        f"attempted the same observed read-only workflow. {first_successes}/{len(sessions)} "
        f"completed Task 1 and {repeat_successes}/{len(sessions)} completed the independent "
        f"repeat without facilitator assistance. The sessions recorded {total_failures} "
        f"failure(s). These figures describe this pilot cohort only; they are not an estimate "
        "of adoption across all potential users.",
        "",
        "## Measured results",
        "",
        "| Measure | Result |",
        "|---|---:|",
        f"| Median setup time | {med([s['setup_seconds'] for s in sessions])} |",
        f"| Median first-workflow time after MCP discovery | {med([s['first_seconds'] for s in sessions])} |",
        f"| Median independent-repeat time | {med([s['repeat_seconds'] for s in sessions])} |",
        f"| Median total active session time | {med([s['total_seconds'] for s in sessions])} |",
        f"| Task 1 completion | {first_successes}/{len(sessions)} |",
        f"| Independent repeat completion | {repeat_successes}/{len(sessions)} |",
        f"| Observed failures | {total_failures} |",
        "",
        "Time medians use only participants with the relevant completion timestamp; "
        "each median reports its denominator. Failed and incomplete sessions remain "
        "in the completion-rate denominator.",
        "",
        "## Participant-level evidence",
        "",
        "| ID | OS | MCP client | Setup | Task 1 | Independent repeat | Assists | Failures | Outcome |",
        "|---|---|---|---:|---|---|---:|---:|---|",
    ]
    for s in sessions:
        lines.append(
            f"| {cell(s['participant_id'])} | {cell(s['os'])} | {cell(s['mcp_client'])} | "
            f"{cell(s['setup_seconds'])} | {'yes' if s['first_success'] else 'no'} | "
            f"{'yes' if s['repeat_success'] else 'no'} | {cell(s['facilitator_assists'])} | "
            f"{cell(s['failure_count'])} | {cell(s['outcome'])} |"
        )

    lines.extend(["", "## Recruitment context", ""])
    for relationship, count in sorted(relationships.items()):
        lines.append(f"- {relationship}: {count}")

    lines.extend([
        "",
        "## Observed failures",
        "",
        "| ID | Stage | Category | Observed failure | Recovered | Public issue |",
        "|---|---|---|---|---|---|",
    ])
    if failures:
        for row in failures:
            issue = f"[issue]({row['issue_url']})" if row["issue_url"] else "—"
            lines.append(
                f"| {cell(row['participant_id'])} | {cell(row['stage'])} | {cell(row['category'])} | "
                f"{cell(row['observed_failure'])} | {cell(row['recovered'])} | {issue} |"
            )
    else:
        lines.append("| — | — | — | No failures recorded | — | — |")

    lines.extend([
        "",
        "## Public usability fixes",
        "",
        "| Issue | Severity | Resolution | Public fix |",
        "|---|---|---|---|",
    ])
    for row in fixes:
        lines.append(
            f"| [{cell(row['title'])}]({row['issue_url']}) | {cell(row['severity'])} | "
            f"{cell(row['resolution'])} | [change]({row['fix_url']}) |"
        )

    lines.extend(["", "## Attributable participant feedback", ""])
    for row in quotes:
        lines.append(f"> {row['exact_quote']}")
        lines.append(f"> — {row['attribution']} ({row['participant_id']})")
        lines.append("")

    lines.extend([
        "## Method and limits",
        "",
        "Participants started from a clean installation of this repository. Facilitators "
        "timed setup, actual MCP-tool completion, and an independent repeat on a second "
        "public video. All facilitator interventions and failures were logged. Public data "
        "use participant IDs; quotation attribution was optional and required explicit "
        "permission for the exact wording.",
        "",
        "This was a small observed usability pilot, not a representative market study. "
        "It tested anonymous read-only statistics and comments, not creator authentication "
        "or video publishing. Participants were observed by the project author, which can "
        "influence behavior. No retention, long-term adoption, or external-user publishing "
        "success is claimed.",
        "",
        "## Evidence files",
        "",
        "- [Session data](data/sessions.csv)",
        "- [Failure log](data/failures.csv)",
        "- [Approved quotes](data/quotes.csv)",
        "- [Public fixes](data/fixes.csv)",
        "- [Facilitator protocol](FACILITATOR_PROTOCOL.md)",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="report checkpoint status only")
    args = parser.parse_args()

    try:
        session_rows = read_rows("sessions.csv")
        failure_rows = read_rows("failures.csv")
        sessions = validate_sessions(session_rows, failure_rows)
        observed_ids = {s["participant_id"] for s in sessions}
        quotes = approved_quotes(read_rows("quotes.csv"), observed_ids)
        fixes = published_fixes(read_rows("fixes.csv"), observed_ids)
    except (ValueError, KeyError, OSError) as exc:
        print(f"Evidence validation failed: {exc}", file=sys.stderr)
        return 2

    checks = [
        (len(sessions) >= 5, f"observed external users: {len(sessions)}/5"),
        (len(quotes) >= 3, f"attributable approved quotes: {len(quotes)}/3"),
        (len(fixes) >= 1, f"publicly resolved pilot issues: {len(fixes)}/1"),
    ]
    for passed, label in checks:
        print(f"{'PASS' if passed else 'PENDING'}: {label}")

    if args.check:
        return 0 if all(passed for passed, _ in checks) else 1
    if not all(passed for passed, _ in checks):
        print("Report not written: real pilot evidence is incomplete.", file=sys.stderr)
        return 1

    REPORT_PATH.write_text(render_report(sessions, failure_rows, quotes, fixes), encoding="utf-8")
    print(f"Wrote {REPORT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
