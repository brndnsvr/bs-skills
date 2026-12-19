# bs-skills

Brandon Seaver's agent skills. One set of skills, four ways to use them:
Claude Code, Codex, Pi, or freehand (paste into any AI chat).

## Skills

| Skill | Use it when | What the agent does |
|-------|-------------|---------------------|
| `adhd-mode-slowdown` | Too much is coming at you at once | Brings one decision at a time as a short card, then stops and waits |
| `adhd-mode-finish` | You're done steering and want it finished | Takes the wheel and drives the work to done without asking at each step |
| `session-kanban` | You've lost track of what the session is juggling | Draws one read-only board: Backlog, In flight, Blocked on you, Done (verified) |
| `quality-watch` | Something must keep working (a feed, scraper, app or flow) | Checks it on a schedule, restores a known good state when safe, and makes at most one proven improvement |
| `wrap-up-to-archive` | You want to close a session without losing anything | Lists every thread, verifies what landed, then closes, finishes the rest after one GO, or parks it in a handoff |

The two ADHD modes are opposites, so only one is on at a time. Neither
changes the goal, the quality bar, or your safety rules; they change the pace
and who carries the coordination.

### adhd-mode-slowdown

Off until you ask: run the skill, or say "slow down" or "one thing at a time."

- The agent orders the work and tells you the count, not the list.
- Each reply starts with `N of M · <title> · <done> done · <parked> parked`.
- Each reply carries one decision as a fixed card: what, why, the
  recommendation with a % leaning, and the main risk.
- It stops and waits, never working ahead on later items.
- "Skip" or "park" sets an item aside. "Where are we?" gets open, done, and
  parked.
- Silence is never approval. Anything irreversible or outward-facing is
  confirmed right before it happens.

Turn it off with the skill's `off` argument or "exit slowdown."

### adhd-mode-finish

Hand the work over by running the skill, or in plain words: "take the wheel,"
"bring it home," "you handle the rest."

- The agent works out the finish line and states it in two or three lines,
  then acts.
- It makes routine choices itself and doesn't stop to ask "should I
  continue?"
- It checks enough to trust the result, then stops checking.
- A handoff is not approval for production writes, remote-device changes,
  pushes to shared branches, sending or publishing, unrecoverable deletes, or
  new credentials. Those still need your OK.
- It ends with a truthful state: **done**, **ready for approval**, or
  **blocked**.

Stop it with "stop," the skill's `off` argument, or by turning slowdown on.

### session-kanban

Run the skill, or ask "show me a kanban of what you have."

- Builds the board from the session's task list, any tracker file it keeps,
  and the conversation. It changes nothing and starts no work.
- Cards it hasn't re-checked carry ⚠️ and say "not checked"; it never guesses
  a state.
- Ends with the quickest unblock: what you can say to clear one blocked card.
- `fresh` re-reads the tracker first; a column name shows only that column.

### quality-watch

Run the skill to set up a watch, run one check, or ask for status.

- Each pass collects, judges against the contract and the last good result,
  recovers once when it is safe, and records sanitized evidence.
- At most one independent improvement across the whole watch, shared by every
  session and schedule. Zero is a fine outcome.
- Never loosens a check to get a pass, and a scheduled tick can't widen the
  watch.
- Ships a small ledger script (`scripts/watch.py`, Python 3.10+, standard
  library only) and tests under `evals/`.

### wrap-up-to-archive

Runs only when you call it by name; "done" or "wrap up" alone never starts it.

- Lists every thread in the session and checks what actually landed (repos,
  files, services) without changing anything.
- Marks each thread Done, Open or Drop, with proof for Done.
- Then one path: close and save what was learned; or ask one batch of
  decisions, wait for GO, and finish the rest; or park what's stuck in a
  handoff note.
- Pushes, shared trackers, production writes and anything that reaches another
  person still need your OK. It archives the session only where a tool can,
  and only says so when the tool confirms.

## Install

### Claude Code

```text
/plugin marketplace add brndnsvr/bs-skills
/plugin install bs-skills@brndnsvr
```

Skills are namespaced by the plugin: `/bs-skills:adhd-mode-slowdown`,
`/bs-skills:adhd-mode-finish`, `/bs-skills:session-kanban`,
`/bs-skills:quality-watch`, `/bs-skills:wrap-up-to-archive`. Plain words work too.

### Codex

```bash
codex plugin marketplace add brndnsvr/bs-skills
```

```bash
codex plugin add bs-skills@brndnsvr
```

### Pi

```bash
pi install git:github.com/brndnsvr/bs-skills
```

### Freehand

For any chat or agent without skill support, open the file in
[`freehand/`](freehand/) and paste its contents:

- [`freehand/adhd-mode-slowdown.md`](freehand/adhd-mode-slowdown.md)
- [`freehand/adhd-mode-finish.md`](freehand/adhd-mode-finish.md)
- [`freehand/session-kanban.md`](freehand/session-kanban.md)
- [`freehand/quality-watch.md`](freehand/quality-watch.md) (rules only; the ledger script needs the full skill folder)
- [`freehand/wrap-up-to-archive.md`](freehand/wrap-up-to-archive.md)

Any other agent that reads `SKILL.md` folders can use `skills/<name>/` as is.

## Moving from claude-plugins / adhd-mode

This repo was `brndnsvr/claude-plugins`, and the skills shipped as the
`adhd-mode` plugin. To switch in Claude Code:

```text
/plugin uninstall adhd-mode@brndnsvr
/plugin marketplace remove brndnsvr
/plugin marketplace add brndnsvr/bs-skills
/plugin install bs-skills@brndnsvr
```

The old `/adhd-mode on` is now `adhd-mode-slowdown`. The SessionStart hook
and `CLAUDE_MODE_ADHD` are gone; you can remove the variable from your
settings.

## Layout

```text
skills/<name>/SKILL.md            the skill (single source)
skills/<name>/*.md                its mode or workflow text
freehand/<name>.md                paste-ready copies, generated
.claude-plugin/                   Claude Code marketplace and plugin
.codex-plugin/, .agents/plugins/  Codex plugin and marketplace
package.json                      Pi package
scripts/build-freehand.sh         rebuilds freehand/
assets/icon.png                   plugin icon (Claude, Codex)
```

Edit only `skills/`. Then run `make check`, which rebuilds `freehand/`,
fails if it changed without being committed, and validates the Claude
manifests.

## License

MIT. See [LICENSE](LICENSE).
