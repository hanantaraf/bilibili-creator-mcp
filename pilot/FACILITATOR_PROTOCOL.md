# Facilitator protocol

Use this protocol identically for every participant. The unit of evidence is an
observed session, not a self-reported installation.

## 1. Enrol and assign an ID

Confirm that the person is external to the project, has never installed this
repository, and satisfies the prerequisites in `README.md`. Assign the next
participant ID (`P01`, `P02`, …). Record any existing relationship to the author
in the private observation note; report relationships only in aggregate.

Do not count enquiries, recruitment comments, or unobserved self-reports as users.

## 2. Obtain consent before timing

Read the data and quotation terms in the participant guide. Explain that:

- participation and quotation are separate choices;
- screen recording is optional;
- public results use participant IDs;
- a quote requires approval of its exact wording and public attribution; and
- the participant must never disclose cookies, tokens, or private messages.

Record consent in the private observation note. Do not start if consent is absent.

## 3. Preflight without teaching

Confirm Git, Python 3.10+, and the participant's chosen MCP client are installed.
Do not pre-install this package or pre-configure its server. Note the operating
system, client/version, prior MCP experience, and a clean repository/MCP config
state. Start a fresh client session before timing.

## 4. Observe Task 1

Start the UTC timer when the participant opens the repository to begin setup.
Ask the participant to think aloud. Use the participant guide and repository
README; do not demonstrate the workflow.

Record these events with UTC timestamps:

1. `start` — participant begins installation;
2. `mcp_ready` — the client discovers the configured server;
3. `first_complete` — actual tool calls return the required title, views, and
   comment count for `BV17zUMzbEf3`;
4. `repeat_complete` — the independent workflow returns the same evidence for
   `BV193CpzLEat`; and
5. `end` — the participant finishes or reaches the stopping rule.

Success requires evidence that the MCP tools were called. Browser search,
model-memory answers, or facilitator-entered results do not count. Zero views or
comments are valid values if returned by the API.

### Assistance scale

- `A0`: no intervention;
- `A1`: neutral prompt, such as “show me what the error says”;
- `A2`: direct instruction or pointing to the relevant documentation passage;
- `A3`: facilitator types, clicks, or takes control.

Record every intervention in the failure log. Task 1 may be completed with
assistance, but its assistance level must be reported.

### Failure categories

Use `INSTALL`, `CONFIG`, `CLIENT_DISCOVERY`, `TOOL_INVOCATION`, `API`,
`OUTPUT_INTERPRETATION`, or `OTHER`. Preserve the observed error text without
credentials. Do not silently fix an issue during the session.

## 5. Observe the independent repeat

Provide only the second BV ID and the requested output. Do not give hints unless
the participant chooses to stop. The repeat is independent only with `A0`.

Stop after 45 minutes of active work, after a participant asks to stop, or after
both tasks finish. An incomplete session still counts as observed evidence if it
reaches a defined stopping point; it does not count as a successful workflow.

## 6. Collect feedback

Ask, without suggesting positive answers:

1. What was the hardest step?
2. Where did you most nearly stop?
3. What would you change first?
4. What would you tell another developer considering this tool?
5. May we publish that exact response with your name or public handle?

For each publishable quote, save the exact wording, language, chosen attribution,
permission date, and private consent reference. Anonymous quotations may inform
fixes but do not count toward the three-attributable-quote checkpoint.

## 7. Triage and fix publicly

Create or link a public GitHub issue for each reproducible usability failure.
Never include participant secrets or personal information.

Prioritize:

- **P0**: credential/privacy risk or no participant can complete the workflow;
- **P1**: blocks a core task or affects multiple participants;
- **P2**: causes confusion, delay, or preventable recovery work;
- **P3**: polish with little effect on completion.

Resolve the highest-priority verified issues through public issues and commits.
Record issue and fix URLs in `data/fixes.csv`. Do not mark a fix published until
its change is on the public default branch and any relevant tests pass.

## 8. Update evidence and generate the report

After each session, transcribe only anonymized observations into `data/`. Run:

```bash
python3 pilot/build_report.py --check
python3 pilot/build_report.py
```

The generator refuses to produce `pilot/ADOPTION_REPORT.md` until all three
checkpoints are present: five observed external sessions, three consented
attributable quotes, and one publicly resolved pilot issue. Never bypass this
check by inventing participants, quotes, observations, or fixes.
