# Spec for a committed script

Use this when a retro finds the same hand-written script in 3 or more sessions, or when you turn any repeated inline script into a file.

- **Home:** beside the instructions that call it. Use `scripts/` in the skill for that tool, the repo's own scripts folder for one repo, or a dotfiles bin for your own machines.
- **Named at the moment of need:** a line in that skill or AGENTS.md says "to do X, run `path/to/script`". An agent rewrites a script it was never told about.
- **One job, taken as arguments:** the inputs that changed between the inline copies become arguments, with defaults for the common case. No other options.
- **Short output:** a summary, the errors with their paths, and a meaningful exit code. Long output goes to a file, as AGENTS.md "Script output" says.
- **Safe to rerun:** a second run with the same arguments changes nothing more.
- **Tested** when the repo has tests: one test per input shape the inline copies used.

## Threshold

Commit a script when the same inline script shows up in 3 or more sessions, or in 2 sessions at 30 lines or more. Below that, the inline copy costs less than a file someone has to maintain.

## Before you write it

Check whether the work already has a home: a tool (the edit tool replaces a string-replace script), a CLI flag (`--json`, `--watch`), or a script in another skill. Extend the existing one over adding a second.
