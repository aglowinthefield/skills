# skills

Agent skills in plain Agent Skills format, plus `philosophy/PHILOSOPHY.md`.

- Run the tests with `python3 -m unittest discover -s tests`.
- The repo has no CI. Once the tests pass, commit, fast-forward `main` and push.
- Agents load skills from an install clone, not from this checkout. After you push, run `agent-skills-sync` if it is on `PATH`, so the installed skills update.
- Write SKILL.md files and docs in clear-voice, and check them with `skills/clear-voice/scripts/voice-check FILE`.
