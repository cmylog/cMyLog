"""Draw the README's contribution cards using the unauthenticated public calendar."""
import re
import time
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

request = Request("https://github.com/users/cmylog/contributions", headers={"Accept-Language": "en"})
for attempt in range(3):
    try:
        with urlopen(request, timeout=30) as response:
            calendar = response.read().decode()
        break
    except OSError:
        if attempt == 2:
            raise
        time.sleep(4 * (attempt + 1))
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
metrics = [
    ("contributions", "Contributions", sum(counts), "this contribution year", "#efc48b"),
    ("active-days", "Active days", sum(bool(c) for c in counts), "days with any activity", "#8fd3c2"),
    ("longest-run", "Longest run", f"{longest} days", "longest daily streak", "#9bbef0"),
    ("peak-day", "Peak day", max(counts), "contributions on one day", "#e3a6a0"),
]
for slug, label, value, note, accent in metrics:
    Path("assets", f"register-{slug}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="230" height="132" viewBox="0 0 230 132">
<title>{label}: {value}. {note}.</title>
<rect x="1" y="1" width="228" height="130" rx="14" fill="#102c35" stroke="#36565a" stroke-width="1.5"/>
<rect x="18" y="19" width="26" height="3" rx="1.5" fill="{accent}"/>
<circle cx="203" cy="26" r="6" fill="{accent}" opacity=".16"/><circle cx="203" cy="26" r="2.5" fill="{accent}"/>
<text x="18" y="45" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="11" letter-spacing="1.4" fill="#9acbbb">{label.upper()}</text>
<text x="18" y="86" font-family="ui-sans-serif,system-ui,sans-serif" font-size="36" font-weight="700" fill="#f5e4c5">{value}</text>
<text x="18" y="109" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="11" fill="#9ab3ad">{note}</text>
</svg>
''')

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
