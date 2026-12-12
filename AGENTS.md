# skills

Agent skills in plain Agent Skills format.

- Run the tests with `python3 -m unittest discover -s tests`.
- The repo has no CI.
- Agents load the copies `npx skills` installed in `~/.agents/skills`, not this checkout. After you push, run `npx skills update -g -y`. After deleting a skill, also run `npx skills remove -g -y <name>`.
- Write SKILL.md files and docs in clear-voice, and check them with `skills/clear-voice/scripts/voice-check FILE`.
