---
name: wrap-up-to-archive
description: Get the current session to a state the user can archive - list every thread, verify what actually landed, drop stale or contradicting items, then either close it (record learnings, archive), run the rest to done unattended after one batch of the user's decisions and a GO, or park what's stuck in a cold-start handoff and archive. Run only when the user explicitly invokes it by name (as a slash command, a $ mention, or the plugin's namespaced name); never infer it from "done" or "wrap up", or from a request to review or edit this skill.
disable-model-invocation: true
---

# wrap-up-to-archive

Goal: leave this session safe to archive. Take one path below, never on a
guess. Reviewing or editing this skill is not a request to run it.

Focus hint, if any: $ARGUMENTS (it only orders the checks; the whole session
is still in scope).

## 1. List the threads

Every thread from the whole session, earlier turns included: tasks, changes,
questions, promised follow-ups, ideas the user accepted. One line each, no
status yet.

## 2. Verify state yourself (changes nothing)

No fetch, pull, commit, push, cleanup, kill or fix in this step, even to make
a check pass. Read what the work left behind; don't re-run it.

- Each affected repo or worktree, on each affected host (the current directory
  may not own the work):

  ```bash
  (
    set -eu
    date "+%Y-%m-%d %H:%M:%S %Z"; hostname; pwd -P
    git rev-parse --show-toplevel
    git --no-pager status --short --branch --untracked-files=all
    git --no-pager diff --stat; git --no-pager diff --cached --stat
    git --no-pager log -8 --format='%h %cI %s'
    git rev-list --left-right --count 'HEAD...@{upstream}' \
      || echo 'No usable upstream; remote landing is unverified.'
  )
  ```

  Ahead/behind uses cached refs. If "done" depends on a push or merge,
  confirm the remote with a read-only query.
- Every file, host or service the work touched: does it exist and say what
  we expect? Anything run or deployed: output, logs or a live query proving it
  worked.
- Leftovers: temp files, background processes, debug flags, placeholders.
  Each one is a thread.
- Use only access this session already used; don't open a new host, service
  or credential just to verify. What you can't read back is unverified.

Keep errors visible; an error is not a clean result. Don't truncate lists.
A clean tree, saved plan or "done" badge proves nothing about tests, deploys
or acceptance. Memory and old output are leads; re-read before relying on
them. No readback means unverified. Leave unrelated dirty files alone.

## 3. Verdict per thread

| Status | Meaning |
|---|---|
| Done | You can point to proof it took effect |
| Open | Started, unfinished or unverified; or accepted but never acted on |
| Drop | The user dropped it, or it is stale, superseded, or conflicts with a standing rule or earlier decision (instruction files, memory, worklogs, tracker, git history). Name the rule or decision. Dropping something the user asked for needs their yes |

Flag each Open item that needs the user's OK: production writes or deploys,
any push or merge to a shared or protected branch or one that triggers a
pipeline, remote device changes, anything that reaches another person,
unrecoverable deletes, credentials, anything that costs money.

Show the table, then take one path.

## Path A — nothing Open: close

1. **Save what we learned.** Anything durable that lives only in this
   conversation (decisions, gotchas, fixes, working commands, rejected
   options) goes where the project already keeps it: its work records,
   runbooks or docs, following that repository's own rules and any record
   locations the user's instruction files name. No such place:
   don't create one; list the learnings in the final report and say they are
   saved nowhere else. Already recorded: verify, don't copy. Nothing durable:
   say so; don't invent a record.
2. Read back every file you wrote or relied on.
3. Commit only those files, if committing is that repo's normal flow. Push
   only if the user already approved pushing to that remote and branch, in
   this session or in their instruction files; otherwise leave the commit
   local and report it as unpushed.
4. Report files written, separately from files only verified.
5. Close (see Closing).

The agent's own memory files are optional and follow their own rules; this
skill does not authorize a memory change.

## Path B — work Open: finish it

1. **One batch of decisions.** Every question, approval or input still needed
   from the user, numbered, each with your recommended answer. Skip if none.
2. **The run.** Ordered steps that take every ungated Open item to done,
   verified and committed, with the check for each. Tag each step
   `[verified]` (you confirmed the path works) or `[unverified]` (best guess).
   List every commit, push, merge, delete and external call the run will
   make; GO covers only what is listed.
3. End with: "Answer the batch and reply GO to run it." Then stop.

On GO (with the user's answers): run it to the end with no check-ins. Stop
only at a gate the user hasn't cleared or a real failure. Then go back to
step 2 of this skill and verify again; Path A if nothing is Open, Path C if
something is still stuck.

## Path C — still stuck: park it

For what needs the user live (a gate, a credential, a judgment call mid-run):

1. Write a handoff note a fresh session can pick up cold: goal,
   current state, what's done and verified, exact next step, open decisions,
   files/branches/commits involved, and the rules it must respect.
2. Put it where the work belongs, not only in chat: the project's existing
   work record, or a new handoff file beside the work if there is none
   (report the path). Add it to a tracker issue only when the tracker is the
   user's own or they already approved posting there; a shared tracker
   notifies other people. Link both if both exist.
3. Commit what's finished (local commit; pushing follows the Path A rule).
   Nothing half-applied unless the note says so. Leave a new handoff file
   uncommitted unless the repo already keeps such notes.
4. Read the note back, report its location, then close (see Closing).

## Unclear

If you can't tell which path applies, name the fact you couldn't establish
and stop. Never close on a guess.

## Closing

Finish with a done/not-done list, then close by tool:

- **A tool that archives this session is in your tool list** (in the
  desktop app, a session-management `archive_session` tool): after the full
  report, call it for this session (`session_id: "self"` where it takes one)
  with a one-line reason, as the very last action. Typing the command is the user's
  consent to that archive once Path A or C is complete.
- **No archive tool** (CLI, IDE, web): don't call one. End with this line,
  exactly, as plain text:

      Work here is complete and you can Archive the session.

Only claim it's archived if the tool confirms it. On a refusal, failure or
unclear result, report it and stop. Never delete session files or kill
processes instead.
