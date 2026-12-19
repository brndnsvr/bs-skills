---
name: session-kanban
description: Show this session's own work as a small kanban board in chat — Backlog, In flight, Blocked on you, Done (verified) — built from the session's task list, its tracker file and the conversation. Read-only. Use for "/session-kanban", "show me a kanban of what you have", "board of backlog / in flight / blocked".
argument-hint: "[fresh|<column>]"
---

# Session kanban

Render what THIS session is carrying as one markdown table in chat.
Read-only: change no files, send nothing, start no work.

## 1. Gather (no new work)

Sources, in order. Use what exists; skip what doesn't.

1. The session's task list and anything the conversation already
   established: asks sent to other agents, open questions to the user,
   results checked.
2. A tracker file the session keeps or was pointed at (for example a
   `*tracker*.md` file in the project folder). Read it fresh; it may be
   newer than your memory of it.
3. Delegated work (subagents, background tasks, other sessions you started): use
   the last thing you actually read from it. Do not re-poll just to
   draw the board, unless the user asks for a fresh read.

Get the time from the system clock, never a guess: `date "+%-I:%M %p"` on
macOS or Linux, `Get-Date -Format "h:mm tt"` in PowerShell.

## 2. Sort each item into one column

| Column | Goes here |
|---|---|
| 📥 Backlog | Known, not started: parked, noted only, offered, not re-checked |
| 🔄 In flight | Started and not yet verified done (yours or a worker's). Name the worker in the header if one agent does most of it, e.g. "In flight (<worker>)" |
| ⛔ Blocked on you | Waits on a decision, OK or action from the user |
| ✅ Done today (verified) | Finished AND checked this session. Done but unchecked stays In flight |

Rules:
- Each card: **ID in bold** (the tracker's ID, or a short tag) + one
  short plain line saying what it is or what's needed. Numbers welcome.
- Add ⚠️ to any card whose state you have not checked since you sent it,
  and say "not checked" in the card. Never guess a state.
- Blocked cards say the decision in a few words ("approve or reject",
  "option A or B").
- Group related items into one card (e.g. **T3/T4/T6**) rather than
  repeating the same ask.
- Keep the board to about 8 rows. If a column overflows, keep the most
  important and add a last card "+N more".

## 3. Output

Exactly this shape, nothing before it:

```
Here's the board as of about <time>.

| 📥 Backlog | 🔄 In flight | ⛔ Blocked on you | ✅ Done today (verified) |
|---|---|---|---|
| **X1** ... | **Y1** ... | **Z1** ... | **W1** ... |
| ... | | ... | |
```

Fill rows top-down per column; leave empty cells blank. Drop a column
only if it would be empty AND the user asked for specific columns.

After the table, at most two lines:
- **The quickest unblock is <ID>.** One sentence: what the user says to clear it.
- ⚠️ line naming any unchecked In-flight items and when you'll check them.

No other commentary, no menu, no follow-up suggestions. If the session has no
tracked work, say so in one line instead of drawing an empty board.

## Arguments

- `/session-kanban` — the board.
- `/session-kanban fresh` — re-read the tracker and any delegated
  worker's latest output first (still read-only), then draw.
- `/session-kanban <column>` — only that column, as a bullet list.
