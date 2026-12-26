"""Build the public station as static, independently linkable pages."""
import json
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

OUT = Path("docs")
HOME = "https://github.com/cmylog"
routes = {"index": "Station", "projects": "Projects", "library": "Library",
          "signals": "Signals", "vinland": "Vinland Saga"}


def api(path):
    with urlopen("https://api.github.com/" + path, timeout=25) as response:
        return json.load(response)


def page(route, title, intro, body):
    links = []
    for target, name in routes.items():
        current = ' aria-current="page"' if route == target else ""
        links.append(f'<a href="{target}.html"{current}>{name}</a>')
    (OUT / f"{route}.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · cmylog</title><link rel="stylesheet" href="style.css"><script defer src="features.js"></script></head>
<body><header><strong>b-log_ / field station</strong><nav aria-label="Station pages">{' '.join(links)}</nav></header>
<main><p class="label">NORTHBOUND &nbsp; / &nbsp; {routes[route].upper()}</p><h1>{title}</h1><p>{intro}</p>{body}</main>
<footer><a href="{HOME}">GitHub overview</a><a href="https://t.me/cMyLog">Telegram</a><a href="https://x.com/cMyLog1">X</a> · life happens, i log.</footer></body></html>
""")


def filters(groups, label):
    options = "".join(f'<option>{escape(g)}</option>' for g in sorted(set(groups)))
    return f'''<div class="filters"><label>Search<input id="query" type="search"></label>
<label>{label}<select id="group"><option value="">All</option>{options}</select></label>
<output id="count" aria-live="polite"></output></div>'''


def card(link, title, description, tag):
    return f'''<article class="card" data-group="{escape(tag)}"><small>{escape(tag)}</small>
<h2><a href="{escape(link)}">{escape(title)}</a></h2><p>{escape(description)}</p></article>'''


repos = []
number = 1
while True:
    batch = api(f"users/cmylog/repos?type=owner&per_page=100&page={number}")
    repos.extend(batch)
    if len(batch) < 100:
        break
    number += 1
repos.sort(key=lambda r: r["pushed_at"], reverse=True)
descriptions = {"lockin-app": "A look inside the TypeScript app behind the lock-in dashboard.",
                "cmylog": "Source for the profile, field station, and daily refresh."}
projects = []
languages = Counter()
for repo in repos:
    language = repo["language"] or "Unclassified"
    languages[language] += 1
    description = repo["description"] or descriptions.get(repo["name"].lower(), "Browse the source and commit history.")
    projects.append(card(repo["html_url"], repo["name"], description, language))
page("projects", "Project dock", "Open a repository or narrow the dock by its primary language.",
     filters(languages, "Language") + '<div class="grid">' + "".join(projects) + '</div>')

tree = api("repos/cmylog/myNotes/git/trees/main?recursive=1")
if tree["truncated"]:
    raise ValueError("Incomplete notes tree")
notes = []
topics = Counter()
for entry in tree["tree"]:
    path = Path(entry["path"])
    if path.suffix != ".md" or path.name.lower() == "readme.md" or len(path.parts) < 2:
        continue
    topic = path.parts[0].replace("-", " ").title()
    topics[topic] += 1
    url = f"{HOME}/myNotes/blob/main/{quote(str(path))}"
    notes.append(f'<li data-group="{escape(topic)}"><a href="{url}">{escape(path.stem)}</a><br><small>{escape(topic)}</small></li>')
page("library", "Reading room", f"{len(notes)} study notes from myNotes. Search a title or pick a shelf.",
     filters(topics, "Shelf") + "<ul>" + "".join(notes) + "</ul>")

def bars(counts):
    return "".join(f'<p>{escape(name)} · {count}<br><progress aria-label="{escape(name)}" max="{max(counts.values())}" value="{count}"></progress></p>'
                   for name, count in counts.most_common())

readme = Path("README.md").read_text()
latest = readme.split("<!-- log:start -->")[1].split("<!-- log:end -->")[0]
page("signals", "Signal room", "A snapshot of the public repositories and the study archive.",
     f'<div class="grid"><section class="card"><h2>Repos by primary language</h2>{bars(languages)}</section>'
     f'<section class="card"><h2>Notes by shelf</h2>{bars(topics)}</section></div><h2>Latest project transmissions</h2>{latest}')

rounds = [
    ("Who created the manga?", ["Makoto Yukimura", "Takehiko Inoue", "Naoki Urasawa"], "Makoto Yukimura"),
    ("Whose journey does the story follow?", ["Leif", "Thorfinn", "Canute"], "Thorfinn"),
    ("What does Leif describe across the sea?", ["A fortress", "A lost fleet", "Vinland"], "Vinland"),
]
quiz = []
for i, (prompt, answers, answer) in enumerate(rounds):
    choices = "".join(f'<label><input required type="radio" name="q{i}" value="{a}"> {a}</label>' for a in answers)
    quiz.append(f'<fieldset data-answer="{answer}"><legend>{prompt}</legend>{choices}<output></output></fieldset>')
page("vinland", "Beyond the sea", "A spoiler-light Vinland Saga field guide.",
     '''<img class="hero" src="northbound.svg" alt="A striped longship sail under the northern lights">
<div class="grid"><article class="card"><small>01 / BEGIN HERE</small><h2>Thorfinn</h2><p>Watch what he pays attention to when the adults talk. Stories of distant shores and stories of battle offer him very different futures.</p></article>
<article class="card"><small>02 / LOOK CLOSER</small><h2>The horizon</h2><p>Keep track of who sees the sea as a road, who sees it as a border, and who has no choice about crossing it.</p></article></div>
<details><summary>Watch order</summary><p>Start with Season 1, then Season 2. Give the quieter conversations as much attention as the fights.</p></details>
<details><summary>A question for after an episode</summary><p>Which character made a decision that cost them something? Did the story frame it as strength?</p></details>
<h2>Three-question lore check</h2><form id="quiz">''' + "".join(quiz) +
     '<button>Check answers</button> <output id="score" aria-live="polite"></output></form>')

page("index", "Northbound.", "Backend engineering, Fedora, and coffee. Choose a destination.",
     '<img class="hero" src="northbound.svg" alt="Longship on a northern sea"><div class="grid">' +
     card("projects.html", "Project dock", f"Explore {len(repos)} public repositories by language.", "01 / CODE") +
     card("library.html", "Reading room", f"Search {len(notes)} notes across {len(topics)} shelves.", "02 / STUDY") +
     card("signals.html", "Signal room", "Repository languages, study topics and recent commits.", "03 / ACTIVITY") +
     card("vinland.html", "Beyond the sea", "A Vinland Saga field guide and lore quiz.", "04 / AFTER HOURS") + '</div>')
