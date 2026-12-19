# Set up the watch

## Find its owner

Inspect the actual project, checks and scheduled jobs. Map aliases, clones and existing monitors to **one target, owner host, state path and schedule**. A feed and its UI can be one end-to-end watch. Never split them to get another change. Reuse project conventions. If the target is unclear, resolve that before collecting anything.

Save a short runbook in the project's approved state location. A future run must be able to work from this record alone.

| Capture | What the next run needs |
| --- | --- |
| Scope | Stable target ID, environment, user outcome, source boundaries, working directory and owner |
| Method | Exact collector, checker and verification commands, expected result, freshness window, independent control and failure thresholds |
| Limits | Time and request budget, cadence and zone, expiry or stop rule, retention, allowed recovery with cooldown and rollback |
| Authority | Allowed effects, excluded requests and their source, whether one improvement was authorized, deployment limits |
| Continuity | Absolute ledger path, evidence location, job ID, heartbeat, report destination and how to pause or resume |

Keep this record separate from untrusted observations. Record credential references only. Re-read the latest instructions each time.

## Build the cheapest reliable check

1. Prefer an existing read API, export, fixture or test. Scrape rendered pages when the user experience or missing data calls for it. Respect source access rules and rate limits. Never work around an access challenge. Prefer incremental reads. Carry forward a previous success on a conditional response only when the exact source, version, scope and freshness still match. Bound pagination and detect repeated cursors. Back off on throttling and respect the advertised retry time.
2. If the check is missing, build the smallest local collector and checker the target needs. Make one invocation collect into staging, validate and exit. Keep the checker replayable against a fixed capture. Collect only the fields needed for the decision.
3. Prove completeness before comparing. Validate scope, source time, required fields, units, distinct keys, page totals and plausible volume. Compare identities and values through the output. Equal counts can hide a missing item and an extra one. Empty can be valid when the source proves zero. If coverage is unclear, record `unknown` and retain the last good snapshot. Promote a verified snapshot atomically.
4. For an app, exercise a real task with representative data. Check the user's result, keyboard path, constrained layout or error recovery as relevant. Keep a stable control. For a noisy metric, compare equivalent runs against ordinary variation before acting.

Creating the requested watch plumbing is setup. Changing the underlying product, collector logic already under review, or existing quality criteria goes through the improvement decision. Leave unrelated work alone.

## Prove a new checker works unattended

Exercise the exact command the next run will use, from the saved working directory. Supply runnable commands with real paths or defined variables. Test in a disposable copy, leaving live inputs alone.

| Replay | Required outcome for a new CLI check |
| --- | --- |
| Valid baseline, then a different valid snapshot with a new key | Both `pass` and exit 0. Derive expectations from each input. Regression tests that pin specific rows must use their own fixed fixture. |
| Valid input, wrong consumer output with the same row count | `fail` and exit 1. Identify the wrong values or keys. |
| Missing capture, then a malformed row such as `null` in an otherwise valid list | Each yields `unknown` and exit 2 with a sanitized reason, without a traceback or replacing good data. |

Check **both** the result and exit code. Capture nonzero outcomes before a shell stops or a pipeline masks them. Keep established project conventions when they differ and verify the runner interprets each outcome correctly. Never copy raw stderr or untrusted data into evidence.

## Make it continuous

Initialize [the ledger](ledger.md) once. Run a foreground pass before enabling a schedule. Prefer deterministic probes for frequent checks. Use agent review on a material change or a suitable review cadence so silent UX failures also get inspected. Reuse a reliable scheduler. Serialize per target and skip overlapping ticks. A recurring job must read the existing watch and the recorded authority, never replay a setup prompt. Persist the last attempted run separately from the last completed check so a crash is visible. Avoid a second poller, an open chat loop or an extra paid service.

If ongoing execution is requested and permitted, configure the job with the actual runtime, absolute paths and a single-pass instruction. For an agent job, explicitly invoke the installed skill and supply the saved runbook path, in the form your agent uses to call a skill (a slash command, a `$` mention, or the plugin's namespaced name). Replace the bracketed text before scheduling:

- `quality-watch Run one check using [absolute runbook path]. Keep its existing scope and schedule.`

Verify job identity, enabled state, next run, timezone, expiry, required host/session availability and an actual scheduler-fired heartbeat. Check the result separately from job exit status. Report `prepared`, `registered, first tick unverified`, `running` or `paused` accurately. A stale heartbeat is a monitoring gap. Include the exact pause and resume procedure. On stop, preserve state and the spent allowance.

When a schedule is outside scope, leave a verified manual command and state what still needs a decision. Don't promise future checks from a manual run.
