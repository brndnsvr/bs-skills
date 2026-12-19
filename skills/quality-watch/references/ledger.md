# One local ledger per watch

Use [watch.py](../scripts/watch.py) with Python 3.10+ and SQLite on the designated owner. It records evidence pointers and serializes decisions. It never schedules, scrapes, heals, edits a target or judges the evidence itself.

Set `WATCH` to the absolute path of this skill's `scripts/watch.py` and `DB` to the watch's stable absolute database path on local storage. Use an approved private state directory outside checkouts and sync folders unless the user designates a sandbox. Every agent must reach the same owner and file. Separate files or hosts cannot coordinate. Do not derive a new path from a day, run, checkout, agent or issue.

## First setup only

After checking for an existing watch, initialize once with a lowercase target slug. The default allows no improvements. Append `--allow-one` only when the user has authorized an automatic improvement.

```sh
python3 "$WATCH" "$DB" init "$TARGET"
```

If the user later enables the first change for a previously observation-only watch, `arm` moves `off` to `open` once. No reset command exists. Never initialize, arm, replace or duplicate state from a scheduled tick.

## Every pass

```sh
python3 "$WATCH" "$DB" status
```

Confirm `target` matches the saved watch. Reconcile any `pending` action against actual work and readbacks. A pending action may already have run. Never repeat it. A missing ledger, rejected command, wrong host or ambiguous ownership prevents action. Continue permitted observations only.

Write a new, nonempty local summary of at most 1 MiB for **each** observation, including every retry or readback you record. Use a UTC timestamp with microseconds or a unique run ID in the filename. Create it exclusively (Python `open(path, "x")`). A date or stage alone can collide. The ledger cannot recover a file overwritten before the call.

Include the actual UTC collection time, input SHA-256 or build revision, source and coverage, exact check, expected and actual results, limitations and redacted supporting links. Preserve prior files. Paths and digests are single-use. Never relabel an old result. Use `RESULT` of `pass`, `fail` or `unknown`.

```sh
python3 "$WATCH" "$DB" record "$RESULT" "$EVIDENCE"
```

The JSON includes `latest` and `last_good` with UTC record times, evidence paths and SHA-256 digests. Check source age separately. Record the complete target result. Never pass a watch on the strength of an unrelated healthy subcheck.

## Only for a qualified action

Use the `latest.id` from **your own** failed observation as `CHECK_ID`. Set `KIND` to `heal` for a preauthorized restoration or `improve` for the [one proven change](proof.md). Use a stable lowercase `SLUG` for the cause. Check cooldown and authority in the runbook.

```sh
python3 "$WATCH" "$DB" reserve "$KIND" "$CHECK_ID" "$SLUG"
```

Proceed only when this specific command succeeds and its `pending` matches. A status read is never permission to act. An improvement becomes `spent` immediately. The ledger allows only one pending action and at most one healing attempt between verified passes. Failures never justify a fresh identity.

After the action, run the check again. Use `pending.id` as `ACTION_ID` and a new file as `AFTER`. Report the full post-check of **the watched environment**. If a local fix passes but live still fails, record `fail` for live and note the local result separately. Use `pass` only with verified proof. Otherwise use `fail`, `unknown` for inconclusive verification of a completed action, or `reverted` for confirmed rollback. Leave an action with uncertain execution pending. Continue recording observations while reconciling it.

```sh
python3 "$WATCH" "$DB" finish "$ACTION_ID" "$RESULT" "$AFTER"
```

Read the result back. Each action includes its original `before` and any `after` check, even after later observations. Preserve action evidence, last good evidence and the ledger across restarts. Apply the watch's retention policy to unneeded captures. If this helper is unavailable, keep checking and reporting without automatic changes.
