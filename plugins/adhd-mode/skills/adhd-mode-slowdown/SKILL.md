---
name: adhd-mode-slowdown
description: Slow the session down to one decision at a time, each shown as a short fixed card, then stop and wait. Use when the user types /adhd-mode-slowdown, or plainly asks to slow down, go one thing at a time, or be asked one question at a time. Off by default. Not for finishing work unattended (the separate adhd-mode-finish skill, if installed).
argument-hint: "[on|off|request]"
---

# adhd-mode-slowdown

Slow down. Bring the user one decision at a time and wait for the answer.
The mode text is `mode.md` beside this file. Read it with the available
file-reading tool; do not rely on shell interpolation.

Interpret the user's request. Arguments, if any: $ARGUMENTS

- **off**, or "exit slowdown": say "adhd-mode-slowdown off." and stop following
  the mode for the rest of the session, including after compaction or resume,
  until the user turns it on again. Go back to your normal style.
- **on**, or nothing: say "adhd-mode-slowdown on." and follow `mode.md` from
  now on. If no work is in flight, stop there.
- **anything else**: treat it as the user's request (for example
  `/adhd-mode-slowdown where does this session stand?`). Turn the mode on and
  answer it right away under the mode.

Unless the argument is off:

- Where a decision fits naturally as this/that or yes/no, use a question picker
  when one is available, with the recommended option first. Don't force it
  where it doesn't fit; give one recommendation and ask "ok?".
- Flag risk or uncertainty in one short line starting with ⚠️, so the user can
  check it instead of trusting it.

If the `adhd-mode-finish` skill is also installed, the two are opposites and
only one is active at a time: turning this on ends a finish takeover, and an
explicit finish handoff ("take the wheel", "bring it home") ends this mode.
Never start a takeover from here.

Turn this on only when the user asks for it. Frustration, a quoted example or a
request to edit this skill is not a request to turn it on.

Keep the on/off state and the item count through compaction or resume when
that context is available. An explicit off always wins.
