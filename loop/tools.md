# The tools that core needs

`loop/scripts/adopt.py` reads this table before a run opens and before a repo adopts core. A tool that is missing or older than the oldest version stops both, and the script names the command that fixes it. The script never runs that command: Claude asks Charlie first. A tool that is newer than the tested version goes on, and the page says so.

| Tool | Oldest that works | Tested with | Read with | When missing | When too old |
| --- | --- | --- | --- | --- | --- |
| gstack | 1.102.2.0 | 1.114.1.0 | ~/.claude/skills/gstack/VERSION | `git clone --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack`, then `./setup` in that folder | `/gstack-upgrade` |
| Claude Code | 2.1.332 | 2.1.332 | claude --version | `winget install Anthropic.ClaudeCode` | `claude update` |
| Python | 3.12 | 3.13.17 | python --version | `winget install Python.Python.3.13` | `winget install Python.Python.3.13` |
| GitHub's command line tool | 2.103.3 | 2.103.3 | gh --version | `winget install GitHub.cli` | `winget upgrade GitHub.cli` |

Where the oldest versions come from: gstack has the skill `/build-check` since that version, and Python can read the scripts since that version. Older versions of Claude Code and of GitHub's command line tool were not tried, so the tested version is the oldest one that is known to work.
