"""Let other repos on this computer use the loop, and keep all of them on the last shipped version of core.

    python loop/scripts/adopt.py repo PATH      the repo adopts core: a few lines in its CLAUDE.md and the table of its promises, on the branch adopt-core
    python loop/scripts/adopt.py merge PATH "his words"   after Charlie's yes: bring those lines to main of the repo
    python loop/scripts/adopt.py check PATH     before every push: refuse a key, the owner's own e-mail address or a copy of the loop
    python loop/scripts/adopt.py settle         move all repos to the newest shipped version, unless something is being built in one

Other repos never use the folder core is built in. They use a folder of its own next to it, core-shipped, which holds
the last version that has a tag on main. The list of repos that adopted core is in git's own settings of core on this
computer (loop.repo), so it is in no commit.
"""
import contextlib
import functools
import json
import re
import subprocess
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parents[2]
LOOP = ["PRINCIPLES.md", "TESTS.md", "human-doc", "CLAUDE.md", "run.py", "page.py", "machine.py", "test.py", "tests/control.py", "breaks.py", "runs/TEMPLATE.md", "loop"]
VERSION = r"\d+\.\d+\.\d+(?:\.\d+)?"
MARK, BRANCH = "<!-- core: the loop of this repo -->", "adopt-core"
LIST = "human-doc/promises.md"
EMPTY = b"# All promises\n\nEverything this repo has to do, sorted by topic. Only the owner's yes adds, changes or drops a promise.\n\n| Topic | # | When | What must happen | What must never happen |\n| --- | --- | --- | --- | --- |\n"
CODE = r"(?![\"']?[$<{]|(?:process\.env|import\.meta|os\.environ|env|config|settings|secrets)\.|[A-Za-z_][\w.]*[(\[])"  # a value that is only read by its name
WORDS = r"(?![\"']?[A-Za-z]+(?=[-_,.])(?:[-_,.](?:[A-Za-z]+|\d{1,2}))*(?:[-_.]20\d\d(?:[-_.]\d\d){0,2})?(?:[\"']|,?[ \t]*(?:#.*)?$))"  # ordinary words, numbers of one or two digits and a date at the end, such as change-me-please or release-2026-12-25
NAME = r"[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASSWD)S?\d*(?:_[A-Z0-9_]*)?(?<!_FILE)(?<!_PATH)(?<!_DIR)(?<!_NAME)(?<!_ID)(?<!_URL)"
KEYS = [r"\b(?:sk-(?=[\w-]*\d)[\w-]{20,}|glpat-[\w-]{20,}|npm_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}|(?:sk|rk)_(?:live|test)_\w{10,}|whsec_\w{16,}|re_[A-Za-z0-9]{8}_[A-Za-z0-9]{16,}|SG\.[\w-]{16,}\.[\w-]{16,}|[0-9a-f]{32}-us\d{1,2}\b|eyJ[\w-]{10,}\.eyJ[\w-]{10,}|gh[a-z]_\w{20,}|github_pat_\w{20,}|xox[a-z]-[\w-]{10,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,})", r"-----BEGIN [A-Z ]*PRIVATE KEY",
        r"hooks\.slack\.com/\w+/\w+/\w+", r"://[^\s/:@\"'`]*:(?![$<{*%]|pass(?:word)?@)[^\s/@\"'`]{3,}@",
        r"(?i)(?:password|token|secret|(?:api|access|private|secret|auth)[_-]?key)[\"']?\]?\s*[:=]\s*" + CODE + WORDS + r"[\"'](?=[^\"'\s]*\d)(?=[^\"'\s]*[a-z])[^\"'\s]{12,}[\"']",
        rf"(?i)passw(?:or)?d[\"']?\]?\s*[:=]\s*{CODE}{WORDS}[\"'](?!/)(?:(?=[^\"'\s]*\d)[^\"'\s]{{8,}}|[^\"'\s]{{12,}})[\"']",
        r"(?i)authorization[\"']?\s*[:=,]\s*[\"']?(?:bearer|token|basic)\s+(?=\S*\d)[\w.~+/=-]{12,}",
        rf"^{NAME}={CODE}{WORDS}\S{{12,}}"]
# without quotes a value is a name in a file of code, so these hold for every other file
PLAIN = [rf"^[ \t]*(?:(?:-[ \t]+|[#;/]+[ \t]*)?(?:(?:export|ENV)[ \t]+)?{NAME}=|ENV[ \t]+{NAME}[ \t]+){CODE}{WORDS}\S{{12,}}",
         rf"(?i)^[ \t]*(?:-[ \t]+|[#;/]+[ \t]*)?(?:export[ \t]+)?[\"']?[\w.-]*(?:(?:api|access|private|secret|auth)[_-]?key|token|secret|password|passwd)[\"']?[ \t]*[:=][ \t]*{CODE}{WORDS}(?=\S*\d)(?=\S*[a-z])[\w+/=~!@#%^&*-]{{12,}}[\"']?,?[ \t]*(?:#.*)?$",
         rf"(?i)^[ \t]*(?:-[ \t]+|[#;/]+[ \t]*)?(?:export[ \t]+)?[\"']?[\w.-]*(?:passw(?:or)?d|pwd)[\"']?[ \t]*[:=][ \t]*{CODE}{WORDS}(?=\S*\d)(?=\S*[a-z])[\w+=~!@#%^&*-]{{8,}},?[ \t]*(?:#.*)?$"]
SOURCE = (".py", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".vue", ".svelte", ".go", ".rs", ".rb", ".php", ".java", ".kt", ".swift", ".cs", ".c", ".h", ".cpp")


def git(where, *words, check=True, raw=False, **more):
    done = subprocess.run(["git", "-C", str(where), *words], capture_output=True, **more)
    if check and done.returncode:
        sys.exit(f"refused: git {words[0]} failed in {Path(where).name}: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout if raw else done.stdout.decode("utf-8", "replace").strip()


def numbers(version):
    return tuple(int(part) for part in version.lstrip("v").split("."))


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


def gstack():
    """The version of gstack on this computer."""
    path = Path.home() / ".claude" / "skills" / "gstack" / "VERSION"
    return path.read_text(encoding="utf-8").strip() if path.exists() else "missing"


def made_with():
    """The words of a run report for the versions it is done with."""
    changelog = CORE / "CHANGELOG.md"
    return f"core {top_of(changelog.read_text(encoding='utf-8'))[0] if changelog.exists() else 'without a version'}, gstack {gstack()}"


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
    """What the page says of the versions: the one all repos use, and the one that waits."""
    lines, now, repos = damaged(), in_use(), adopted()
    if now and repos:
        lines.append(f"Every other repo works with core {now[1:]}: {', '.join(repo.name for repo in repos)}.")
        if (new := newest()) != now:
            lines.append(f"Core {new[1:]} waits for {', '.join(building()) or 'the next command of a run'}.")
        if by_hand():
            lines.append(f"The folder {shared().name} was changed by hand. No run of another repo opens, and no new version comes, until that is taken back.")
    return lines


# ---- what may not go to GitHub -----------------------------------------------------------

def own_addresses(repo):
    """The owner's own e-mail addresses, from git's settings on this computer. The ones GitHub makes to hide an address are not private."""
    return {line.lower() for line in git(repo, "config", "--get-all", "user.email", check=False).splitlines() if line and not line.lower().endswith("noreply.github.com")}


def added_lines(patch):
    """From a patch: each file with the lines added to it, and the names of new files under "a file name". A line is cut where it holds no text, so words are found behind the mark at the start of a file, in one with two bytes for a letter, and in one that is no text."""
    files, name, head = {}, "", ""
    for line in patch.split("\n"):
        if line.startswith("diff --git "):
            name, head = "", line
        elif line.startswith("+++ ") and not name:
            name = line[4:].strip().strip('"').removeprefix("b/")
        elif line.startswith("+") and name:
            for text in {line[1:], line[1:].replace("\0", "")}:
                files.setdefault(name, []).extend(one for one in re.split(r"[\0-\x08\r-\x1f\x7f\ufeff\ufffd]+", text) if len(one) > 5)  # nothing private is shorter
        elif not name and line.startswith(("new file ", "rename to ", "copy to ")):
            files.setdefault("a file name", []).append(head)
    return files


def loop_files():
    paths = [found for name in LOOP for found in ([CORE / name] if (CORE / name).is_file() else sorted((CORE / name).rglob("*"))) if found.is_file() and found.suffix != ".pyc"]
    return {path.relative_to(CORE).as_posix(): {line.strip() for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if len(line.strip()) > 20} for path in paths}


def no_keys(repo):
    """The files of which the report of this run says, with Charlie's words, that what looks like a key in them is none."""
    report = Path(repo) / "runs" / f"{git(repo, 'branch', '--show-current', check=False).removeprefix('run/')}.md"
    text = report.read_text(encoding="utf-8", errors="replace") if report.exists() else ""
    return set(re.findall(r'(?m)^- \*\*No key:\*\* `([^`\n]+)`\. Charlie: "[^"\n]{2,}"', text))


def allowed():
    """How many private things may go to GitHub: the number in the list of guardrails."""
    found = re.search(r"(?m)^\| Private things going to GitHub \| (\d+) ", (CORE / "human-doc" / "3-guardrails.md").read_text(encoding="utf-8"))
    return int(found[1]) if found else sys.exit("refused: 3-guardrails.md does not say how many private things may go to GitHub")


def going_out(repo, branch="HEAD"):
    """What would go to GitHub: what is staged, and the commits of the branch that main does not have; for another branch only its commits. Each with its place, its author and the lines it adds to each file."""
    known = lambda name: git(repo, "rev-parse", "-q", "--verify", name, check=False)
    since = [branch, *(["^refs/remotes/origin/main"] if known("refs/remotes/origin/main") else [])] if known(branch) else []
    how = ["--text", "-U0", "--no-color", "--no-ext-diff", "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/"]
    log = git(repo, "log", "-p", "--remerge-diff", *how, "--format=%x00%h%x01%ae %ce%x01%B%x01", *since) if since else ""
    commits = [part.split("\1", 3) for part in re.split(r"(?m)^\0", log)[1:]]  # no line of a patch begins with this sign
    author = " ".join(git(repo, "var", name, check=False) for name in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"))
    looked = [("what is staged", author, added_lines(git(repo, "diff", "--cached", *how)))] if branch == "HEAD" else []
    return looked + [(f"commit {short}", people, {"its message": message.splitlines(), **added_lines(patch)}) for short, people, message, patch in commits]


def seen_in(text, mine, keys=KEYS):
    """What is private in a text, in words that everybody may read."""
    return (["something like a key"] if any(re.search(key, text, re.M) for key in keys) else []) + (["the owner's own e-mail address"] if any(address in text.lower() for address in mine) else [])


def shown(name, mine):
    """The name of a file as it may be printed."""
    return "a file with something private in its name" if seen_in(name, mine) else name


def private(repo, looked):
    """The private things in what would go out, one line for each: a key, a password or the owner's own e-mail address. It names the place and never the words."""
    mine, fine, found = own_addresses(repo), no_keys(repo), []
    for where, people, files in looked:
        if any(address in people.lower() for address in mine):
            found.append(f"the owner's own e-mail address as the author of {where}")
        for name, lines in files.items():
            for what in seen_in("\n".join(lines), mine, KEYS + ([] if name.endswith(SOURCE) else PLAIN)):
                if name in fine and what == "something like a key":
                    print(f"{shown(name, mine)} holds something like a key, {where}. It is let through, because the report of the run says with Charlie's words that it is none.")
                else:
                    found.append(f"{what} in {shown(name, mine)}, {where}")
    return found


def problems(repo, branch="HEAD"):
    """Why it may not go out: more private things than the list of guardrails allows, or a copy of the loop in another repo."""
    looked = going_out(repo, branch)
    found, loop, is_core = private(repo, looked), loop_files(), first_of(repo) == first_of(CORE)
    if len(found) <= allowed():
        found = []
    elif any(line.startswith("something like a key") for line in found):
        found.append('Where it is no key, ask Charlie, and write in the summary of the run report: - **No key:** `FILE`. Charlie: "his words"')
    for where, _people, files in looked:
        for name, lines in files.items():
            kept = {line.strip() for line in lines}
            for source, words in loop.items():
                report = source.endswith("TEMPLATE.md") and re.fullmatch(r"runs/\d[^/]*\.md", name)  # a run report is the form, filled in
                if not is_core and not report and len(words & kept) * 2 > len(words):
                    found.append(f"a copy of the loop, {source}, in {shown(name, own_addresses(repo))}, {where}")
    return found


# ---- adopting a repo ------------------------------------------------------------------

def lines_for_repo():
    where, home = shared(), Path.home()
    place = f"~/{where.relative_to(home).as_posix()}" if where.is_relative_to(home) else where.as_posix()  # no name of a user in a public file
    return f"""{MARK}
## The loop

This repo is worked on by the loop of core, which lives in `{place}` on the owner's computer. Read `CLAUDE.md` there, and the files it names, before doing anything here, and work by them.

- This repo holds only what is its own: its promises and tests, its run reports in `runs/`, and the product. The rules, the scripts, the report form and the guardrails stay in core and are never copied here.
- Its promises are one table, sorted by topic, in `human-doc/promises.md`, and stand in no second list. Only the owner's yes changes it.
- Before every commit and right before every push, `python loop/scripts/adopt.py check` in that folder, with the path of this repo, must find nothing: no key, no e-mail address of the owner, no copy of the loop.
- The command that runs the tests of this repo stands in this file, in a line `gstack:verify: COMMAND` inside an HTML comment. Its planted faults are a list in `tests/faults.json`, each with the command that runs only the check of its promise.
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


def author_of(repo):
    """The author and the committer that git would write now. It refuses the owner's own e-mail address."""
    author, committer = (git(repo, "var", name) for name in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"))
    if any(address in f"{author} {committer}".lower() for address in own_addresses(repo)):
        sys.exit(f"refused: a commit in {repo.name} would carry the owner's own e-mail address. This gives it the address that GitHub makes: git -C \"{repo}\" config user.email \"$(git -C \"{CORE}\" config user.email)\"")
    return author, committer


def adopt(path):
    """Add the lines on a branch of its own. The folder of the repo and its main are not touched, and the branch appears only when its commit is complete."""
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
        author, committer = author_of(repo)
    if not shared().exists():
        if not newest():
            sys.exit("refused: no version of core is shipped yet, so there is nothing a repo could adopt")
        git(CORE, "worktree", "add", "-q", "--detach", str(shared()), newest())
    if not done:
        end = b"\r\n" if b"\r\n" in old and b"\n" not in old.replace(b"\r\n", b"") else b"\n"
        new = old + (b"" if not old else end if old.endswith(b"\n") else end * 2) + lines_for_repo().encode().replace(b"\n", end)
        lists = [name for name in git(repo, "-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", base).splitlines() if name.lower() in ("promises.md", LIST)] if base else []
        if len(lists) > 1:
            sys.exit(f"refused: {repo.name} has two lists of promises, {' and '.join(lists)}. Make one of them, on main, and adopt again.")
        if not lists and any((repo / name).exists() for name in ("PROMISES.md", LIST)):
            sys.exit(f"refused: the list of promises of {repo.name} is not in a commit on main, and would be left behind. Commit it first.")
        table = git(repo, "cat-file", "blob", f"{base}:{lists[0]}", raw=True) if lists else EMPTY
        moves = b"" if lists == [LIST] else (f"D {lists[0]}\n" if lists else "").encode() + f"M 100644 inline {LIST}\ndata {len(table)}\n".encode() + table + b"\n"
        named = git(repo, "grep", "-lF", lists[0], base, check=False).splitlines() if lists and moves else []
        said = b"Adopt the loop of core\n"
        head = f"commit refs/heads/{BRANCH}\nauthor {author}\ncommitter {committer}\ndata {len(said)}\n".encode() + said + (f"from {base}\n".encode() if base else b"")
        # git takes this as one whole: the files somebody works on and what they have staged stay as they are
        git(repo, "fast-import", "--quiet", "--done", input=head + f"M {row[0][:6] if row else '100644'} inline {row[1] if row else 'CLAUDE.md'}\ndata {len(new)}\n".encode() + new + b"\n" + moves + b"done\n")
        git(repo, "config", "loop.lines", git(repo, "rev-parse", f"refs/heads/{BRANCH}"))  # the commit Charlie sees, and the only one that gets to main
    if repo not in listed():
        git(CORE, "config", "--add", "loop.repo", repo.as_posix())
    print(f"{repo.name}: " + ("it has adopted core already, and nothing in it changed" if done else f"the lines are on the branch {BRANCH}. Main gets them after Charlie's yes: python loop/scripts/adopt.py merge PATH \"his words\""))
    if not done and not lists:
        print("It had no PROMISES.md, so its table is empty: its next run puts every promise of the repo there")
    if not done and named:
        print(f"Its list of promises is {LIST} now. These files still name the old place: {', '.join(name.split(':', 1)[1] for name in named)}")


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
        if base:
            author_of(repo)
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
    elif words == ["settle"]:
        settle()
        print("\n".join(notes()) or "no repo has adopted core")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
