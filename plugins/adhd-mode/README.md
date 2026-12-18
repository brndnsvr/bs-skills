# adhd-mode

Two working modes for Claude Code, built for an ADHD brain. They aim at
opposite ends of the same problem, so only one is on at a time.

| Skill | Use it when | What Claude does |
|-------|-------------|------------------|
| `adhd-mode-slowdown` | Too much is coming at you at once | Brings one decision at a time as a short card, then stops and waits |
| `adhd-mode-finish` | You're done steering and want it finished | Takes the wheel and drives the work to done without asking at each step |

Neither mode changes the goal, the quality bar, or your safety rules. They
change the pace and who carries the coordination.

## adhd-mode-slowdown

Off until you ask. Turn it on with `/adhd-mode:adhd-mode-slowdown`, or just
say "slow down" or "one thing at a time."

- Claude orders the work and tells you the count, not the list.
- Each reply starts with `N of M · <title> · <done> done · <parked> parked`.
- Each reply carries one decision as a fixed card: what, why, the
  recommendation with a % leaning, and the main risk.
- Claude stops and waits. It never works ahead on later items.
- After you decide, it does the item, says what it verified, and brings the
  next one.
- "Skip" or "park" sets an item aside without losing it. "Where are we?"
  gets open, done, and parked.
- Silence is never approval. Anything irreversible or outward-facing is
  confirmed right before it happens.

Turn it off with `/adhd-mode:adhd-mode-slowdown off` or "exit slowdown."

## adhd-mode-finish

Hand the work over with `/adhd-mode:adhd-mode-finish`, or in plain words:
"take the wheel," "bring it home," "you handle the rest."

- Claude works out the finish line from the session and states it in two
  or three lines, then acts.
- It makes routine choices itself and doesn't stop to ask "should I
  continue?"
- It checks enough to trust the result, then stops checking.
- It brings you only a decision that really matters, one at a time.
- A handoff is not approval for production writes, remote-device changes,
  pushes to shared branches, sending or publishing, unrecoverable deletes,
  or new credentials. Those still need your OK.
- It ends with a truthful state: **done**, **ready for approval**, or
  **blocked**.

Stop it with `/adhd-mode:adhd-mode-finish off`, "stop," or by turning
slowdown on.

## Install

```text
/plugin marketplace add https://github.com/brndnsvr/claude-plugins
/plugin install adhd-mode@brndnsvr
```

Start a new session. Both skills are then available.

## Upgrading from 0.3.x

0.4.0 replaces the single `/adhd-mode on|off` skill:

- `/adhd-mode on` is now `/adhd-mode:adhd-mode-slowdown` (same card-at-a-time
  mode).
- The SessionStart hook and the `CLAUDE_MODE_ADHD` variable are gone. Turn
  slowdown on in the session when you want it; you can remove the variable
  from your settings.
- `adhd-mode-finish` is new.

To update an existing install:

```text
/plugin marketplace update brndnsvr
/plugin update adhd-mode@brndnsvr
```

## Layout

```text
skills/adhd-mode-slowdown/SKILL.md   the slowdown switch
skills/adhd-mode-slowdown/mode.md    the slowdown mode text
skills/adhd-mode-finish/SKILL.md     the finish handoff
skills/adhd-mode-finish/finish.md    the finish workflow
```
