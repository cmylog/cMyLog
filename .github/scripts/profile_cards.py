"""Draw the README's contribution cards using the unauthenticated public calendar."""
import re
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

request = Request("https://github.com/users/cmylog/contributions", headers={"Accept-Language": "en"})
with urlopen(request, timeout=30) as response:
    calendar = response.read().decode()
cells = re.findall(r'data-date="([\d-]+)"\s+id="([^"]+)"', calendar)
tips = dict(re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on ', calendar))
days = sorted((date.fromisoformat(day), int(tips[key].replace(",", "")) if tips[key] != "No" else 0)
              for day, key in cells)
if len(days) < 365:
    raise ValueError("Public calendar is incomplete; keep the previous charts")


def card(filename, height, title, body):
    Path("assets", filename).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}">
<title>{title}</title><rect width="800" height="{height}" rx="12" fill="#102c35"/>
<g font-family="monospace" fill="#f5e4c5">{body}</g></svg>\n''')


def text(x, y, value, size=14, color="#f5e4c5"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{value}</text>'


counts = [count for _, count in days]
streak = longest = 0
for count in counts:
    streak = streak + 1 if count else 0
    longest = max(longest, streak)
metrics = [("Contributions", sum(counts)), ("Active days", sum(bool(c) for c in counts)),
           ("Longest run", f"{longest} days"), ("Peak day", max(counts))]
body = text(26, 32, "SHIP'S REGISTER   /   PUBLIC CONTRIBUTION YEAR", 15, "#94c6b8")
for i, (label, value) in enumerate(metrics):
    x = 26 + i * 194
    body += text(x, 82, value, 34) + text(x, 110, label, 15)
card("register.svg", 135, "Contribution totals, active days, longest streak and peak day", body)

recent = days[-30:]
peak = max(1, max(c for _, c in recent))
points = [(44 + i * 712 / 29, 151 - c * 80 / peak) for i, (_, c) in enumerate(recent)]
line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
body = text(26, 32, "TIDE TABLE   /   DAILY CONTRIBUTIONS", 16, "#94c6b8")
for level in (0, .5, 1):
    y = 151 - level * 80
    body += f'<path d="M44 {y}h712" stroke="#34535a" stroke-dasharray="4 5"/>'
body += f'<polygon points="44,151 {line} 756,151" fill="#315957"/><polyline points="{line}" fill="none" stroke="#efc48b" stroke-width="3"/>'
body += text(43, 186, recent[0][0]) + text(667, 186, recent[-1][0])
body += text(44, 57, f"Peak: {peak if any(c for _, c in recent) else 0}", 13)
card("tides.svg", 202, "Thirty-day public contribution chart", body)
