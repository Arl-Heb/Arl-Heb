"""Count the lines of code in a list of public repos.

Each repo is downloaded (latest version only) into a temporary folder,
counted, and thrown away. Only uses the standard library and git.

What counts as a line of code:
  - a line with something on it (blank lines are skipped)
  - in a file written in a programming, markup or style language (see CODE)
What is left out, so the number is code somebody wrote rather than code
that was downloaded or made by a tool:
  - folders of installed or built files (see SKIP_FOLDERS)
  - minified and bundled files, and any file whose lines are far too long
    to have been typed by hand
  - anything listed under "lines_skip" in profile.json
"""

import os
import pathlib
import subprocess
import tempfile

CODE = {
    ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".py", ".cs", ".xaml", ".html", ".htm",
    ".css", ".scss", ".sql", ".java", ".php", ".sh", ".ps1", ".vue", ".svelte",
    ".c", ".cpp", ".h", ".go", ".rs", ".rb", ".kt", ".swift",
}

SKIP_FOLDERS = {
    ".git", "node_modules", "vendor", "vendors", "dist", "build", "out", "bin", "obj",
    "venv", ".venv", "env", "__pycache__", "coverage", ".next", ".vercel", "site-packages",
    "third_party", "packages", "migrations", "Migrations", "playwright-report", "test-results",
}

SKIP_ENDINGS = (".bundle.js", ".Designer.cs", ".g.cs", ".generated.cs")

# a hand written file averages well under this many characters a line
LONGEST_AVERAGE_LINE = 220


def count_folder(folder, skip=()):
    """Count the lines of code under one folder. skip is a list of path parts to leave out."""
    folder = pathlib.Path(folder)
    total = 0
    for here, folders, names in os.walk(folder):
        folders[:] = [name for name in folders if name not in SKIP_FOLDERS]
        for name in names:
            if pathlib.Path(name).suffix.lower() not in CODE:
                continue
            if ".min." in name or name.endswith(SKIP_ENDINGS):
                continue
            path = pathlib.Path(here) / name
            # "portfolio/work/alley-apparel/index.html", the way lines_skip is written
            relative = folder.name + "/" + path.relative_to(folder).as_posix()
            if any(part in relative for part in skip):
                continue
            try:
                data = path.read_bytes()
            except OSError:
                continue
            if len(data) > 1_500_000 or b"\0" in data[:4000]:
                continue
            lines = [line for line in data.splitlines() if line.strip()]
            if not lines or len(data) / len(lines) > LONGEST_AVERAGE_LINE:
                continue
            total += len(lines)
    return total


def count_repos(login, names, skip=()):
    """Download each repo and count it. Returns {repo name: lines}, missing any that failed."""
    counts = {}
    with tempfile.TemporaryDirectory() as temp:
        for name in names:
            target = pathlib.Path(temp) / name
            url = "https://github.com/%s/%s" % (login, name)
            try:
                subprocess.run(["git", "clone", "--quiet", "--depth", "1", url, str(target)],
                               check=True, timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except (subprocess.SubprocessError, OSError):
                print("Could not download", name, "so its lines are not counted this time")
                continue
            counts[name] = count_folder(target, skip)
    return counts
