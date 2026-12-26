"""Refresh the profile log from public default-branch commits."""

import html
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

entries = []
for repo in ("pirlo", "myNotes", "obsidian-notes", "lockin-app"):
    url = f"https://api.github.com/repos/cmylog/{repo}/commits?per_page=1"
    try:
        with urlopen(url, timeout=20) as response:
            commits = json.load(response)
    except HTTPError as error:
        if error.code in (404, 409):
            continue
        raise
    if commits:
        latest = commits[0]
        date = latest["commit"]["committer"]["date"]
        title = html.escape(latest["commit"]["message"].partition("\n")[0])
        link = f"https://github.com/cmylog/{repo}/commit/{latest['sha']}"
        entries.append((date, f'<li><code>{date[:10]}</code> · <a href="{link}">{repo}</a> — {title}</li>'))

lines = [line for _, line in sorted(entries, reverse=True)[:3]]
log = "\n".join(["<ul>", *lines, "</ul>"]) if lines else "No public updates yet."
readme = Path("README.md")
start, end = "<!-- log:start -->", "<!-- log:end -->"
before, rest = readme.read_text().split(start)
_, after = rest.split(end)
readme.write_text(f"{before}{start}\n{log}\n{end}{after}")
