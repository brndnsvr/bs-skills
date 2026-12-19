# Decide whether to spend the one change

The allowance belongs to the entire watch. Use it only for a real problem the review uncovered. If a direct user request needs doing, track it separately under its own authority. Never count it as the discovery or quietly add it to the patch.

## Before any edit

1. **Establish origin.** Read the current request and the watch's exclusions. Check relevant prior requests, tickets and work in flight that are available for this target. Record where the finding first surfaced, what was observed and what it affects. Exclude an existing assignment or issue, a renamed request, a subtask needed by requested work and a defect introduced by this run. Uncertain origin stays a finding.
2. **Prove the gap.** Name the user task, expected outcome, observed barrier, repeatable steps, relevant revision and scope. Rule out stale data, access trouble, instrumentation failure and environment drift. Capture the failure while the target is unchanged. A scratch reproducer is fine. Decide the pass condition and an independent control in advance.
3. **Challenge the choice.** Try the most plausible benign explanation. Prefer clear user harm, strong evidence and a narrow reversible fix. For competing candidates, pick the strongest on those measures. Defer the others without queuing automatic work. If proof, reversibility or authority is missing, keep the allowance open.
4. **Reserve once.** Save the origin, evidence, predicted result and rollback in the failure summary. Recheck target identity, scope, baseline and authorization. Reserve the failed observation in [the ledger](ledger.md). One root cause may include the minimal test and code it needs. No opportunistic cleanup, unrelated polish, deploy or changes to this skill.

## What qualifies

| Observation | Proof to collect |
| --- | --- |
| A feed silently loses valid records | On the same capture, reconcile exact keys and values through the real consumer. Reproduce the failure, then pass the same check. Also try an unseen valid record and a record that must stay excluded. |
| A dialog hides a required action | At the affected viewport and input method, show the blocked task and why. Repeat after the change. Confirm the action is reachable, focus returns correctly and a second viewport still works. Save paired captures or an interaction trace. |
| A slow interaction disrupts completion | Compare like-for-like runs, including a representative control. Show a material improvement outside normal variation. Check output correctness and error handling. |
| A page could look nicer | Taste alone does not qualify. Identify and demonstrate a real comprehension, accessibility or task barrier before editing. |

## After the edit

A regression test with fixed expected values must own a fixed input. Never hard-code today's rows against a rolling capture. For a changing feed, run the actual new test in a disposable copy with an added valid record in the feed. A correct refresh must still pass. If it fails, fix the test within the same change before closing the reservation.

Repeat the unchanged reproduction and verify the adjacent control, relevant native tests and final diff. Confirm the result at the entry point the user uses. Record what improved and what could still be wrong. A green build alone or a prettier screenshot alone proves too little.

If a new regression appears or the original failure persists, stop. Undo only the owned change when safe and verify rollback. Preserve the evidence even on failure. If an interrupted operation may still be running, inspect before any further action. The reservation stays spent regardless of outcome.
