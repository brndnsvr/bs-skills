---
name: adhd-mode-finish
description: Take over and push the current work through to the end without asking at each step. Use when the user types /adhd-mode-finish, or hands the work over in plain words, such as take the wheel, bring it home, you handle the rest, or I need you to finish this. No slash command or exact phrase required. Not for slowing down to one question at a time (the separate adhd-mode-slowdown skill, if installed).
argument-hint: "[goal or deadline|off]"
---

# adhd-mode-finish

The user is handing over execution. Own the remaining coordination and finish
the authorized task. The workflow is `finish.md` beside this file. Read it with
the available file-reading tool; do not rely on shell interpolation.

Interpret the user's request. Arguments, if any: $ARGUMENTS

- **off**, "stop", or "exit finish mode": end the takeover and return control
  to the user. Acknowledge briefly. This ends the mode, not authorization for
  unrelated ongoing work.
- **a goal or deadline**, nothing, or a handoff phrase ("take the wheel",
  "bring it home", or an equivalent): read `finish.md` and carry out the
  existing task. The handoff itself is sufficient; do not ask for ceremonial
  confirmation.
- **a status question**: answer it briefly, then resume. A question is
  steering, not a stop.

Recognize handoff intent, not a fixed phrase list. Any clear request to take
over and finish the current work starts this mode without a slash command or
confirmation. Mere frustration, quoted examples, hypothetical discussion or a
request to edit this skill is not a handoff.

If the `adhd-mode-slowdown` skill is also installed, the two are opposites
and only one is active at a time: a handoff ends slowdown, and turning
slowdown on ends the takeover. Without it, a plain request to slow down or
stop ends the takeover.

Preserve the active handoff, the goal and the user's decisions through
compaction or resume when that context is available. An explicit off always
wins. A new session without a retained handoff does not inherit a takeover.
