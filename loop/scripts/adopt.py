"""Let other repos on this computer use the loop, and keep all of them on the last shipped version of core.

    python loop/scripts/adopt.py repo PATH      the repo adopts core: a few lines in its CLAUDE.md, on the branch adopt-core
    python loop/scripts/adopt.py merge PATH "his words"   after Charlie's yes: bring those lines to main of the repo
    python loop/scripts/adopt.py check PATH     refuse a key, the owner's own e-mail address or a copy of the loop in a commit
    python loop/scripts/adopt.py tools          compare the tools on this computer with loop/tools.md
    python loop/scripts/adopt.py settle         move all repos to the newest shipped version, unless something is being built in one

Other repos never use the folder core is built in. They use a folder of its own next to it, core-shipped, which holds
the last version that has a tag on main. The list of repos that adopted core is in git's own settings of core on this
computer (loop.repo), so it is in no commit.
"""
import contextlib
import functools
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parents[2]
LOOP = ["PRINCIPLES.md", "TESTS.md", "GUARDRAILS.md", "CLAUDE.md", "run.py", "page.py", "test.py", "breaks.py", "runs/TEMPLATE.md", "loop"]
VERSION = r"\d+\.\d+\.\d+(?:\.\d+)?"
MARK, BRANCH = "<!-- core: the loop of this repo -->", "adopt-core"
CODE = r"(?![\"']?[$<{]|(?:process\.env|import\.meta|os\.environ|env|config|settings|secrets)\.|[A-Za-z_][\w.]*[(\[])"  # a value that is only read by its name
WORDS = r"(?![\"']?[A-Za-z]+(?:[-_,.][A-Za-z]+)+[\"']?[ \t]*(?:#.*)?$)"  # ordinary words, such as change-me-please
NAME = r"[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASSWD)S?\d*(?:_[A-Z0-9_]*)?(?<!_FILE)(?<!_PATH)(?<!_DIR)(?<!_NAME)(?<!_ID)(?<!_URL)"
KEYS = [r"\b(?:sk-[\w-]{20,}|(?:sk|rk)_(?:live|test)_\w{10,}|whsec_\w{16,}|re_[A-Za-z0-9]{8}_[A-Za-z0-9]{16,}|SG\.[\w-]{16,}\.[\w-]{16,}|[0-9a-f]{32}-us\d{1,2}\b|eyJ[\w-]{10,}\.eyJ[\w-]{10,}|gh[a-z]_\w{20,}|github_pat_\w{20,}|xox[a-z]-[\w-]{10,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,})", r"-----BEGIN [A-Z ]*PRIVATE KEY",
        r"hooks\.slack\.com/\w+/\w+/\w+", r"://[^\s/:@\"'`]*:(?![$<{*%]|pass(?:word)?@)[^\s/@\"'`]{3,}@",
        r"(?i)(?:password|token|secret|(?:api|access|private|secret|auth)[_-]?key)[\"']?\]?\s*[:=]\s*[\"'](?=[^\"'\s]*\d)(?=[^\"'\s]*[a-z])[^\"'\s]{12,}[\"']",
        r"(?i)authorization[\"']?\s*[:=,]\s*[\"']?(?:bearer|token|basic)\s+(?=\S*\d)[\w.~+/=-]{12,}",
        rf"^{NAME}={CODE}{WORDS}\S{{12,}}"]
# without quotes a value is a name in a file of code, so these hold for every other file
PLAIN = [rf"^[ \t]*(?:(?:-[ \t]+)?(?:(?:export|ENV)[ \t]+)?{NAME}=|ENV[ \t]+{NAME}[ \t]+){CODE}{WORDS}\S{{12,}}",
         rf"(?i)^[ \t]*(?:-[ \t]+)?(?:export[ \t]+)?[\"']?[\w.-]*(?:(?:api|access|private|secret|auth)[_-]?key|token|secret|password|passwd)[\"']?[ \t]*[:=][ \t]*{CODE}(?=\S*\d)(?=\S*[a-z])[\w+/=~!@#%^&*-]{{12,}}[\"']?,?[ \t]*(?:#.*)?$"]
SOURCE = (".py", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".vue", ".svelte", ".go", ".rs", ".rb", ".php", ".java", ".kt", ".swift", ".cs", ".c", ".h", ".cpp")


def git(where, *words, check=True, raw=False, **more):
    done = subprocess.run(["git", "-C", str(where), *words], capture_output=True, **more)
    if check and done.returncode:
        sys.exit(f"refused: git {words[0]} failed in {Path(where).name}: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout if raw else done.stdout.decode("utf-8", "replace").strip()


def numbers(version):
    return tuple(int(part) for part in version.lstrip("v").split("."))


# ---- the tools --------------------------------------------------------------------

def tools():
    """The rows of loop/tools.md, each by the names of its columns."""
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in (CORE / "loop" / "tools.md").read_text(encoding="utf-8").splitlines() if line.startswith("|")]
    return [dict(zip(rows[0], row)) for row in rows[2:]]


def version_of(tool):
    """The version of a tool on this computer, or nothing when it is not there."""
    how = tool["Read with"]
    try:
        if how.startswith("~"):
            out = Path(how).expanduser().read_text(encoding="utf-8")
        else:
            name, *words = how.split()
            path = sys.executable if name == "python" else shutil.which(name)
            out = subprocess.run([path, *words], capture_output=True, text=True, encoding="utf-8").stdout if path else ""
    except OSError:
        return ""
    found = re.search(r"\d+(?:\.\d+)+", out)
    return found.group(0) if found else ""


@functools.cache
def seen():
    """Every tool with the version it has here."""
    return [(tool, version_of(tool)) for tool in tools()]


def need_tools():
    """Refuse to go on while a tool is missing or too old, and name the command that fixes it."""
    wrong = [f"{tool['Tool']} {f'{version} is too old, {tool['Oldest that works']} is the oldest that works' if version else 'is missing'}. This fixes it: {tool['When too old' if version else 'When missing']}"
             for tool, version in seen() if not version or numbers(version) < numbers(tool["Oldest that works"])]
    if wrong:
        sys.exit("refused: " + "\n".join(wrong))


# ---- the versions of core ------------------------------------------------------------

def folders(repo):
    """The folders of a repo that still exist, each with the name of the run it is on, the first one first."""
    found = re.findall(r"(?m)^worktree (.*)\n(?:(?!worktree |branch ).*\n)*(?:branch refs/heads/(?:run/)?(.*))?", git(repo, "worktree", "list", "--porcelain") + "\n")
    return {Path(path): run for path, run in found if Path(path).exists()}


@functools.cache
def shared():
    """The folder with the last shipped version, which every other repo uses."""
    first = next(iter(folders(CORE)))
    return first.with_name(f"{first.name}-shipped")


def newest():
    """The tag of the last shipped version: only a tag on what GitHub's main holds counts."""
    tags = [tag for tag in git(CORE, "tag", "--merged", "origin/main").split() if re.fullmatch(f"v{VERSION}", tag)]
    return max(tags, key=numbers, default="")


def in_use():
    return git(shared(), "describe", "--tags", "--exact-match", check=False) if shared().exists() else ""


def top_of(changelog):
    """The newest version in the text of a changelog, and its note."""
    found = re.search(rf"^## \[?({VERSION})\b[^\n]*\n(.*?)(?=^## |\Z)", changelog, re.M | re.S)
    return (found.group(1), found.group(2).strip()) if found else ("", "")


def due(at):
    """The tag that a merge has to set, or nothing when the loop is as it was on main. It refuses a changed loop without a new number and a note. `at` runs git in the folder that is merged."""
    if not at("diff", "--name-only", "origin/main", "HEAD", "--", *LOOP):
        return ""
    number, note = top_of(at("show", "HEAD:CHANGELOG.md"))
    last = max((tag for tag in at("tag").split() if re.fullmatch(f"v{VERSION}", tag)), key=numbers, default="v0.0.0")
    if not note or numbers(number) <= numbers(last):
        sys.exit(f"refused: the loop changed, and CHANGELOG.md does not open with a version above {last[1:]} and a note on it")
    return f"v{number}"


def made_with():
    """The words of a run report for the versions it is done with."""
    changelog = CORE / "CHANGELOG.md"
    gstack = next(tool for tool in tools() if tool["Tool"] == "gstack")
    return f"core {top_of(changelog.read_text(encoding='utf-8'))[0] if changelog.exists() else 'without a version'}, gstack {version_of(gstack) or 'missing'}"


def listed(core=CORE):
    """Every repo that adopted core, also one that is damaged or gone."""
    return [Path(line) for line in git(core, "config", "--get-all", "loop.repo", check=False).splitlines()]


def sound(repo):
    """Whether git can read a repo. Two paths are the same here when they are the same for this computer, so on Windows capital letters make no difference."""
    first = re.match(r"worktree (.*)", git(repo, "worktree", "list", "--porcelain", check=False) if repo.is_dir() else "")
    return bool(first) and Path(first[1]) == repo


def adopted(core=CORE):
    """The repos on this computer that adopted core and can be read."""
    return [repo for repo in listed(core) if sound(repo)]


def damaged():
    """A line for each repo that adopted core and cannot be read. Its runs count nowhere, and every other repo goes on."""
    return [f"The repo {repo.name} cannot be read by git. Its runs are not shown and not counted, and no new version of core comes, until its folder is whole again or Charlie says that it is gone for good." for repo in listed() if not sound(repo)]


def building():
    """The runs of other repos in which something is being built: from step 4 on, until they are over, also while they are aborted. A log or a repo that cannot be read counts too."""
    held = [f"{repo.name}, which git cannot read" for repo in listed() if not sound(repo)]
    for repo in adopted():
        for folder, name in folders(repo).items():
            log = folder / "runs" / f"{name}.times.jsonl"
            if log.exists():
                note = ""
                try:
                    steps = [json.loads(line)["step"] for line in log.read_text(encoding="utf-8").strip().splitlines()]
                    note = ", which was aborted" if steps[-1] == "aborted" else ""
                    step = [step for step in steps if step != "aborted"][-1]
                except (ValueError, LookupError, TypeError):
                    step = "10"
                if step in ("4", "5", "6", "7", "8", "9", "10"):
                    held.append(f"the run {name} in {repo.name}{note}")
    return held


def by_hand():
    """What somebody changed by hand in the folder with the shipped version."""
    return git(shared(), "status", "--porcelain") if shared().exists() else ""


def settle():
    """Move all repos to the newest shipped version together, unless something is being built in one of them."""
    now = in_use() if (CORE / ".git").exists() else ""
    new = newest() if now else ""
    if new and new != now and not building() and not by_hand():
        git(shared(), "switch", "-q", "--detach", new)


def notes():
    """What the page says of the versions: the one all repos use, the one that waits, and the tools that are newer than the tested ones."""
    lines, now, repos = damaged(), in_use(), adopted()
    if now and repos:
        lines.append(f"Every other repo works with core {now[1:]}: {', '.join(repo.name for repo in repos)}.")
        if (new := newest()) != now:
            lines.append(f"Core {new[1:]} waits for {', '.join(building()) or 'the next command of a run'}.")
        if by_hand():
            lines.append(f"The folder {shared().name} was changed by hand. No run of another repo opens, and no new version comes, until that is taken back.")
    return lines + [f"Core was not tested with {tool['Tool']} {version}, only with {tool['Tested with']}." for tool, version in seen() if version and numbers(version) > numbers(tool["Tested with"])]


# ---- what stays out of a commit ----------------------------------------------------------

def own_addresses(repo):
    """The owner's own e-mail addresses, from git's settings on this computer. The ones GitHub makes to hide an address are not private."""
    return {line.lower() for line in git(repo, "config", "--get-all", "user.email", check=False).splitlines() if line and not line.lower().endswith("noreply.github.com")}


def added_lines(patch):
    """From a patch: each file with the lines added to it."""
    files, name = {}, ""
    for line in patch.split("\n"):
        if line.startswith("+++ "):
            name = line[4:].strip().strip('"').removeprefix("b/")
        elif line.startswith("diff --git "):
            name = ""
        elif line.startswith("+") and name:
            files.setdefault(name, []).append(line[1:].rstrip("\r"))
    return files


def loop_files():
    paths = [found for name in LOOP for found in ([CORE / name] if (CORE / name).is_file() else sorted((CORE / name).rglob("*"))) if found.is_file() and found.suffix != ".pyc"]
    return {path.relative_to(CORE).as_posix(): {line.strip() for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if len(line.strip()) > 20} for path in paths}


def no_keys(repo):
    """The files of which the report of this run says, with Charlie's words, that what looks like a key in them is none."""
    report = Path(repo) / "runs" / f"{git(repo, 'branch', '--show-current').removeprefix('run/')}.md"
    text = report.read_text(encoding="utf-8", errors="replace") if report.exists() else ""
    return set(re.findall(r'(?m)^- \*\*No key:\*\* `([^`\n]+)`\. Charlie: "[^"\n]{2,}"', text))


def problems(repo, branch="HEAD"):
    """What may not go into a commit: in what is staged, and in the commits of the branch that main does not have; for another branch only its commits. It names the place and never the words."""
    known = lambda name: git(repo, "rev-parse", "-q", "--verify", name, check=False)
    since = [branch, *(["^refs/remotes/origin/main"] if known("refs/remotes/origin/main") else [])] if known(branch) else []
    how = ["-U0", "--no-color", "--no-ext-diff", "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/"]
    commits = [part.split("\1") for part in git(repo, "log", "-p", *how, "--format=%x00%h%x01%ae %ce%x01%B%x01", *since).split("\0")[1:]] if since else []
    author = " ".join(git(repo, "var", name, check=False) for name in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"))
    looked = [("what is staged", author, added_lines(git(repo, "diff", "--cached", *how)))] if branch == "HEAD" else []
    looked += [(f"commit {short}", people, {"its message": message.splitlines(), **added_lines("\1".join(patch))}) for short, people, message, *patch in commits]
    mine, loop, is_core, found = own_addresses(repo), loop_files(), first_of(repo) == first_of(CORE), []
    fine, looks = no_keys(repo), False
    for where, people, files in looked:
        if any(address in people.lower() for address in mine):
            found.append(f"the owner's own e-mail address as the author of {where}")
        for name, lines in files.items():
            text = "\n".join(lines)
            if any(re.search(key, text, re.M) for key in KEYS + ([] if name.endswith(SOURCE) else PLAIN)):
                if name in fine:
                    print(f"{name} holds something like a key, {where}. It is let through, because the report of the run says with Charlie's words that it is none.")
                else:
                    looks = found.append(f"something like a key in {name}, {where}") or True
            if any(address in text.lower() for address in mine):
                found.append(f"the owner's own e-mail address in {name}, {where}")
            kept = {line.strip() for line in lines}
            for source, words in loop.items():
                report = source.endswith("TEMPLATE.md") and re.fullmatch(r"runs/\d[^/]*\.md", name)  # a run report is the form, filled in
                if not is_core and not report and len(words & kept) * 2 > len(words):
                    found.append(f"a copy of the loop, {source}, in {name}, {where}")
    return found + (['Where it is no key, ask Charlie, and write in the summary of the run report: - **No key:** `FILE`. Charlie: "his words"'] if looks else [])


# ---- adopting a repo ------------------------------------------------------------------

def lines_for_repo():
    where, home = shared(), Path.home()
    place = f"~/{where.relative_to(home).as_posix()}" if where.is_relative_to(home) else where.as_posix()  # no name of a user in a public file
    return f"""{MARK}
## The loop

This repo is worked on by the loop of core, which lives in `{place}` on the owner's computer. Read `CLAUDE.md` there, and the files it names, before doing anything here, and work by them.

- This repo holds only what is its own: its promises and tests, its run reports in `runs/`, and the product. The rules, the scripts, the report form and the guardrails stay in core and are never copied here.
- Before every commit, `python loop/scripts/adopt.py check` in that folder, with the path of this repo, must find nothing: no key, no e-mail address of the owner, no copy of the loop.
- The command that runs the tests of this repo stands in this file, in a line `gstack:verify: COMMAND` inside an HTML comment. Its planted faults are a list in `tests/faults.json`.
"""


@functools.cache
def first_of(path):
    """The first folder of the repo that holds a path, or nothing outside a repo."""
    top = git(path, "rev-parse", "--show-toplevel", check=False) if Path(path).is_dir() else ""
    return next(iter(folders(top))) if top else None


def claude_md(repo, start):
    """The CLAUDE.md of a repo at a commit, whatever way it is written: how git lists it, and what it holds."""
    row = next((line.split("\t") for line in git(repo, "ls-tree", start).splitlines() if line.split("\t")[1].lower() == "claude.md"), None)
    return row, git(repo, "cat-file", "blob", f"{start}:{row[1]}", raw=True) if row else b""


def repo_for_run(path):
    """The repo a run works in, when it is another one than core. It refuses a repo that did not adopt core, and any other version of core than the shipped one."""
    repo = first_of(path)
    if repo is None or repo == first_of(CORE):
        return None
    if repo not in adopted():
        sys.exit(f"refused: {repo.name} has not adopted core")
    if CORE != shared() or by_hand():
        sys.exit(f"refused: a run in another repo uses the shipped version of core, as it was shipped. Give this command to the scripts in {shared()}")
    return repo


def test_command(home):
    """The command that runs the tests of a repo, from the line for it in its CLAUDE.md."""
    path = Path(home) / "CLAUDE.md"
    found = re.search(r"<!-- gstack:verify: (.+?) -->", path.read_text(encoding="utf-8", errors="replace") if path.exists() else "")
    return found.group(1) if found else sys.exit(f"refused: the CLAUDE.md of {Path(home).name} has no line <!-- gstack:verify: COMMAND --> with the command that runs its tests")


def adopt(path):
    """Add the lines on a branch of its own. The folder of the repo and its main are not touched, and the branch appears only when its commit is complete."""
    need_tools()
    repo = first_of(Path(path).resolve())
    if repo is None:
        sys.exit(f"refused: {path} is no git repo")
    if repo == first_of(CORE):
        sys.exit("refused: this is core itself")
    if git(repo, "remote"):
        git(repo, "fetch", "-q", "origin")
    known = dict(line.split() for line in git(repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads", "refs/remotes/origin/main").splitlines())
    base, branch = known.get("refs/remotes/origin/main") or known.get("refs/heads/main"), known.get(f"refs/heads/{BRANCH}")
    if not base and set(known) - {f"refs/heads/{BRANCH}"}:
        sys.exit(f"refused: {repo.name} has no branch main")
    held = {start: claude_md(repo, start) for start in (base, branch) if start}
    done = [start for start, (_row, text) in held.items() if MARK.encode() in text]
    if not done and branch:
        sys.exit(f"refused: {repo.name} has a branch {BRANCH} that is not from core")
    if not done:
        row, old = held.get(base, (None, b""))
        if not row and (repo / "CLAUDE.md").exists():
            sys.exit(f"refused: the CLAUDE.md of {repo.name} is not in a commit on main, and the lines would clash with it. Commit it first.")
        if row and not row[0].startswith("100"):
            sys.exit(f"refused: {row[1]} in {repo.name} is a link to another file. Say which file gets the lines.")
        author, committer = (git(repo, "var", name) for name in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"))
        if any(address in f"{author} {committer}".lower() for address in own_addresses(repo)):
            sys.exit(f"refused: a commit in {repo.name} would carry the owner's own e-mail address. This gives it the address that GitHub makes: git -C \"{repo}\" config user.email \"$(git -C \"{CORE}\" config user.email)\"")
    if not shared().exists():
        if not newest():
            sys.exit("refused: no version of core is shipped yet, so there is nothing a repo could adopt")
        git(CORE, "worktree", "add", "-q", "--detach", str(shared()), newest())
    if not done:
        end = b"\r\n" if b"\r\n" in old and b"\n" not in old.replace(b"\r\n", b"") else b"\n"
        new = old + (b"" if not old else end if old.endswith(b"\n") else end * 2) + lines_for_repo().encode().replace(b"\n", end)
        said = b"Adopt the loop of core\n"
        head = f"commit refs/heads/{BRANCH}\nauthor {author}\ncommitter {committer}\ndata {len(said)}\n".encode() + said + (f"from {base}\n".encode() if base else b"")
        # git takes this as one whole: the files somebody works on and what they have staged stay as they are
        git(repo, "fast-import", "--quiet", "--done", input=head + f"M {row[0][:6] if row else '100644'} inline {row[1] if row else 'CLAUDE.md'}\ndata {len(new)}\n".encode() + new + b"\ndone\n")
        git(repo, "config", "loop.lines", git(repo, "rev-parse", f"refs/heads/{BRANCH}"))  # the commit Charlie sees, and the only one that gets to main
    if repo not in listed():
        git(CORE, "config", "--add", "loop.repo", repo.as_posix())
    print(f"{repo.name}: " + ("it has adopted core already, and nothing in it changed" if done else f"the lines are on the branch {BRANCH}. Main gets them after Charlie's yes: python loop/scripts/adopt.py merge PATH \"his words\""))


def merge(path, words):
    """After Charlie's yes: bring the lines to main of the repo, also when it has no main yet. Only the commit that adopting made gets there, and nothing else that lies on its branch."""
    repo = first_of(Path(path).resolve())
    if repo not in listed():
        sys.exit(f"refused: {path} has not adopted core")
    if not re.match(r"\W*(yes|right)\b", words, re.I):
        sys.exit("refused: the lines get to main only after Charlie's yes. Give his words, which begin with yes or right.")
    if "origin" not in git(repo, "remote").split():
        sys.exit(f"refused: {repo.name} has no remote called origin. Make an empty repo for it on GitHub, and connect it: git remote add origin ADDRESS")
    git(repo, "fetch", "-q", "origin")
    base, lines = git(repo, "rev-parse", "-q", "--verify", "refs/remotes/origin/main", check=False), git(repo, "config", "--get", "loop.lines", check=False)
    if base and MARK.encode() in claude_md(repo, base)[1]:
        print(f"{repo.name}: main has the lines already")
    elif not lines:
        sys.exit(f"refused: nobody knows which commit of {repo.name} holds the lines. Give a branch {BRANCH} that is there another name, and adopt again: python loop/scripts/adopt.py repo PATH")
    else:
        tree = git(repo, "merge-tree", "--write-tree", base, lines, check=False) if base else ""
        if base and not re.fullmatch(r"[0-9a-f]{40,64}", tree):
            sys.exit(f"refused: main of {repo.name} has changed in the same place as the lines. Give the branch {BRANCH} another name, and adopt again: python loop/scripts/adopt.py repo PATH")
        found = problems(repo, lines)
        if found:
            sys.exit("refused: " + "\n".join(found))
        new = git(repo, "commit-tree", tree, "-p", base, "-p", lines, "-m", f"Merge {BRANCH} into main") if base else lines
        git(repo, "push", "-q", "origin", f"{new}:refs/heads/main")
        print(f"{repo.name}: the lines are on main, and its first run can open")
    bring(functools.partial(git, repo))


def bring(at):
    """Bring the first folder of a repo to the new main when that loses nothing, and say so when it stays behind. Git is asked through `at`."""
    first = re.match(r"worktree (.*)", at("worktree", "list", "--porcelain"))
    if not first:
        return
    with contextlib.suppress(SystemExit):  # git refuses to write over a file it does not know
        if at("-C", first[1], "symbolic-ref", "-q", "--short", "HEAD") == "main" and not at("-C", first[1], "status", "--porcelain", "--untracked-files=no"):
            at("-C", first[1], "merge", "-q", "--ff-only", "origin/main")
        if at("-C", first[1], "rev-parse", "-q", "--verify", "HEAD") == at("rev-parse", "origin/main"):
            return
    print(f"The folder {first[1]} is behind main, because it is not on main or holds work of its own. It was left as it is.")


def main(words):
    if len(words) == 2 and words[0] == "repo":
        adopt(words[1])
    elif len(words) == 3 and words[0] == "merge":
        merge(words[1], words[2])
    elif len(words) == 2 and words[0] == "check":
        found = problems(Path(words[1]))
        sys.exit("refused: " + "\n".join(found)) if found else print("nothing private and no copy of the loop")
    elif words == ["tools"]:
        need_tools()
        print("\n".join(f"{tool['Tool']} {version}" for tool, version in seen()))
    elif words == ["settle"]:
        settle()
        print("\n".join(notes()) or "no repo has adopted core")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
