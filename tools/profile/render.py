"""Draw every SVG panel used by the profile README.

Text and links come from profile.json. Numbers come from data/stats.json and
data/calendar.json, which fetch.py writes. If the data files are not there yet
the stats and night sky panels say so instead of showing made up numbers.

Only uses the standard library.
"""

import datetime
import json
import os
import pathlib
import random
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
ASSETS = ROOT / "assets"
DATA = pathlib.Path(os.environ.get("PROFILE_DATA", HERE / "data"))

# ---------------------------------------------------------------
# Colours: night sky. Black, starlight white, one ice blue accent
# ---------------------------------------------------------------
BG = "#000000"
STAR = "#F8FAFC"
ICE = "#7DD3FC"
MUTED = "#94A3B8"
DIM = "#475569"
FAINT = "#334155"
LINE = "#1E293B"

W = 800      # a narrower canvas makes everything draw bigger in the README column
PAD = 28
EDGE = 16    # outer margin for the card and link boxes
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

STYLE = """
.mono{font-family:%s}
.sans{font-family:%s}
@keyframes tw{0%%,100%%{opacity:.25}50%%{opacity:1}}
@keyframes pulse{0%%,100%%{opacity:.35}50%%{opacity:.9}}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes blink{0%%,49%%{opacity:1}50%%,100%%{opacity:0}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes orbit{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes redraw{0%%{stroke-dashoffset:1;opacity:1}35%%{stroke-dashoffset:0;opacity:1}88%%{stroke-dashoffset:0;opacity:1}100%%{stroke-dashoffset:0;opacity:0}}
@keyframes shoot{0%%{transform:translate(0,0);opacity:0}2%%{opacity:1}9%%{transform:translate(-260px,120px);opacity:0}100%%{transform:translate(-260px,120px);opacity:0}}
.t1{animation:tw 3.1s ease-in-out infinite}
.t2{animation:tw 4.3s ease-in-out infinite}
.t3{animation:tw 5.7s ease-in-out infinite}
.t4{animation:tw 7.9s ease-in-out infinite}
.rise{opacity:0;animation:rise .7s ease-out forwards}
.fade{opacity:0;animation:fade .9s ease-out forwards}
@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important}}
""" % (MONO, SANS)


# ---------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------
def num(value):
    """Short number for SVG attributes, so the files stay small."""
    return ("%.2f" % value).rstrip("0").rstrip(".")


def mono_width(text, size, spacing=0):
    return len(text) * (size * 0.6 + spacing)


def mono(x, y, text, size=12, fill=MUTED, anchor="start", weight=400, spacing=0, extra=""):
    """Monospace text with a fixed width, so it lines up the same on every computer."""
    width = mono_width(text, size, spacing)
    return ('<text class="mono" x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" '
            'text-anchor="%s" textLength="%s" lengthAdjust="spacing" %s>%s</text>'
            % (num(x), num(y), size, weight, fill, anchor, num(width), extra, escape(text)))


def sans(x, y, text, size=14, fill=STAR, weight=400, anchor="start", extra=""):
    return ('<text class="sans" x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" '
            'text-anchor="%s" %s>%s</text>'
            % (num(x), num(y), size, weight, fill, anchor, extra, escape(text)))


def wrap(text, limit):
    """Break a sentence into lines no longer than limit characters."""
    lines = []
    line = ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > limit:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    if line:
        lines.append(line)
    return lines


def svg(width, height, title, body, defs=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s" role="img">\n'
            '<title>%s</title>\n<style>%s</style>\n<defs>%s</defs>\n%s\n</svg>\n'
            % (num(width), num(height), num(width), num(height), escape(title), STYLE, defs, body))


def save(name, text):
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def heading(index, label, y=44):
    """Section title: number, label and a thin line running to the right edge."""
    start = PAD + 30 + mono_width(label, 12, 2) + 18
    return (mono(PAD, y, index, 12, ICE, weight=700)
            + mono(PAD + 30, y, label, 12, STAR, spacing=2)
            + '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s"/>' % (num(start), y - 4, W - PAD, y - 4, LINE))


def starfield(rng, count, width, height, top=0):
    """Scatter small background stars. Some twinkle, most sit still."""
    out = []
    for _ in range(count):
        x = rng.uniform(8, width - 8)
        y = rng.uniform(top + 6, height - 6)
        r = rng.choice([0.5, 0.6, 0.7, 0.9, 1.1])
        fill = rng.choice([STAR, STAR, MUTED, ICE])
        if rng.random() < 0.45:
            cls = rng.choice(["t1", "t2", "t3", "t4"])
            delay = rng.uniform(0, 6)
            out.append('<circle class="%s" style="animation-delay:-%ss" cx="%s" cy="%s" r="%s" fill="%s"/>'
                       % (cls, num(delay), num(x), num(y), r, fill))
        else:
            out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="%s"/>'
                       % (num(x), num(y), r, fill, num(rng.uniform(0.25, 0.7))))
    return "".join(out)


GLOW = ('<radialGradient id="glow"><stop offset="0" stop-color="%s" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (ICE, ICE))


# ---------------------------------------------------------------
# Header: name, typed lines and the Southern Cross drawing itself
# ---------------------------------------------------------------
def typed(lines, x, y, size):
    """Type each line out in turn, hold it, delete it, move to the next."""
    slot = 5.0
    total = slot * len(lines)
    step = size * 0.6
    out = []
    cursor_times = ["0"]
    cursor_values = [num(x)]

    for i, line in enumerate(lines):
        n = len(line)
        times = ["0"]
        values = ["0"]
        events = []
        for k in range(1, n + 1):
            events.append((i * slot + 1.3 * k / n, k))
        for k in range(n - 1, -1, -1):
            events.append((i * slot + 4.1 + 0.5 * (n - k) / n, k))
        for when, k in events:
            times.append("%.4f" % (when / total))
            values.append(num(k * step))
            cursor_times.append("%.4f" % (when / total))
            cursor_values.append(num(x + k * step))

        out.append('<clipPath id="type%d"><rect x="%s" y="%s" width="0" height="%s">'
                   '<animate attributeName="width" calcMode="discrete" dur="%ss" repeatCount="indefinite" '
                   'keyTimes="%s" values="%s"/></rect></clipPath>'
                   % (i, num(x), num(y - size), num(size * 1.5), num(total), ";".join(times), ";".join(values)))
        out.append('<g clip-path="url(#type%d)">%s</g>' % (i, mono(x, y, line, size, ICE)))

    out.append('<rect y="%s" width="%s" height="%s" fill="%s" style="animation:blink 1s steps(1) infinite">'
               '<animate attributeName="x" calcMode="discrete" dur="%ss" repeatCount="indefinite" '
               'keyTimes="%s" values="%s"/></rect>'
               % (num(y - size + 2), num(step * 0.9), num(size * 1.1), ICE, num(total),
                  ";".join(cursor_times), ";".join(cursor_values)))
    return "".join(out)


def header(profile):
    height = 360
    rng = random.Random(1997)

    # Mahutonga, the Southern Cross, with the two pointer stars beside it
    crux = {
        "gacrux": (626, 64, 3.0),
        "acrux": (588, 262, 3.6),
        "mimosa": (536, 176, 3.2),
        "imai": (676, 142, 2.3),
        "ginan": (644, 196, 1.5),
        "hadar": (476, 268, 3.2),
        "rigil": (420, 312, 3.7),
    }
    lines = [("gacrux", "acrux", 0.6), ("mimosa", "imai", 1.5)]

    body = ['<rect width="%s" height="%s" rx="18" fill="%s"/>' % (W, height + 30, BG)]
    body.append('<ellipse cx="610" cy="170" rx="330" ry="210" fill="url(#haze)"/>')
    body.append(starfield(rng, 130, W, height))

    # one shooting star every so often
    body.append('<g style="animation:shoot 11s linear infinite;animation-delay:2s;opacity:0">'
                '<line x1="760" y1="38" x2="720" y2="56" stroke="url(#trail)" stroke-width="1.4" stroke-linecap="round"/></g>')

    for a, b, delay in lines:
        ax, ay, _ = crux[a]
        bx, by, _ = crux[b]
        body.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="1" stroke-opacity=".7" '
                    'pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" '
                    'style="animation:draw 1.6s ease-in-out %ss forwards"/>' % (ax, ay, bx, by, ICE, delay))
    hx, hy, _ = crux["hadar"]
    rx, ry, _ = crux["rigil"]
    body.append('<line class="fade" style="animation-delay:2.8s" x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" '
                'stroke-dasharray="2 6"/>' % (hx, hy, rx, ry, DIM))

    for i, (name, (x, y, r)) in enumerate(crux.items()):
        body.append('<circle cx="%s" cy="%s" r="%s" fill="url(#glow)" style="animation:pulse %ss ease-in-out infinite;'
                    'animation-delay:-%ss"/>' % (x, y, num(r * 5), num(3.5 + i * 0.6), num(i * 0.9)))
        body.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (x, y, r, STAR))

    body.append('<g class="fade" style="animation-delay:3.2s">'
                + mono(646, 286, "MĀHUTONGA", 9.5, DIM, spacing=1.5)
                + mono(646, 301, "SOUTHERN CROSS", 9.5, FAINT, spacing=1.5) + '</g>')

    # words on the left
    body.append('<g class="rise" style="animation-delay:.2s">' + mono(PAD, 96, profile["greeting"], 12, MUTED, spacing=3) + '</g>')
    body.append('<g class="rise" style="animation-delay:.45s">'
                + sans(PAD - 3, 158, profile["name"], 58, STAR, 300, extra='letter-spacing="1"') + '</g>')
    body.append('<line class="fade" style="animation-delay:.9s" x1="%s" y1="186" x2="%s" y2="186" stroke="%s" stroke-width="2"/>'
                % (PAD, PAD + 56, ICE))
    body.append(typed(profile["typed_lines"], PAD, 228, 17))

    y = 268
    for i, line in enumerate(profile["about"]):
        body.append('<g class="rise" style="animation-delay:%ss">%s</g>' % (num(1.1 + i * 0.2), sans(PAD, y, line, 14.5, MUTED)))
        y += 23

    body.append('<g class="fade" style="animation-delay:1.8s">'
                + mono(PAD, 334, profile["location"].upper(), 10, DIM, spacing=1.5)
                + mono(W - PAD, 334, profile["coordinates"], 10, DIM, anchor="end", spacing=1.5) + '</g>')

    defs = (GLOW
            + '<radialGradient id="haze"><stop offset="0" stop-color="%s" stop-opacity=".10"/>'
              '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (ICE, ICE)
            + '<linearGradient id="trail" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s" stop-opacity="0"/>'
              '<stop offset="1" stop-color="%s"/></linearGradient>' % (STAR, STAR))
    title = "%s. %s. %s." % (profile["name"], ". ".join(profile["typed_lines"]), profile["location"])
    save("header.svg", svg(W, height, title, "".join(body), defs))


# ---------------------------------------------------------------
# Stats: tiles that suit the numbers, then a language bar
# ---------------------------------------------------------------
def pick_tiles(stats):
    """Choose which numbers to show. Small counts that say little are left out."""
    since = stats["created_at"][:4]
    options = [
        (True, stats["contributions_year"], "CONTRIBUTIONS, PAST YEAR"),
        (stats["contributions_all"] > stats["contributions_year"], stats["contributions_all"], "CONTRIBUTIONS, ALL TIME"),
        (stats["active_days"] > 0, stats["active_days"], "ACTIVE DAYS, PAST YEAR"),
        (stats["streak_longest"] > 1, stats["streak_longest"], "LONGEST STREAK, DAYS"),
        (stats["streak_current"] > 1, stats["streak_current"], "CURRENT STREAK, DAYS"),
        (bool(stats["busiest_weekday"]), stats["busiest_weekday"], "MOST ACTIVE DAY"),
        (stats["repos"] > 0, stats["repos"], "PUBLIC REPOSITORIES"),
        (len(stats["languages"]) > 1, len(stats["languages"]), "LANGUAGES USED"),
        (stats["pull_requests"] >= 5, stats["pull_requests"], "PULL REQUESTS"),
        (stats["stars"] >= 5, stats["stars"], "STARS EARNED"),
        (stats["followers"] >= 10, stats["followers"], "FOLLOWERS"),
        (True, since, "ON GITHUB SINCE"),
    ]
    tiles = [(value, label) for show, value, label in options if show]
    return tiles[:8] if len(tiles) >= 8 else tiles[:4]


def stats_panel(stats):
    if not stats:
        body = ('<rect width="%s" height="150" fill="%s"/>' % (W, BG) + heading("01", "STATS")
                + sans(PAD, 96, "Numbers arrive with the first refresh.", 15, MUTED))
        save("stats.svg", svg(W, 150, "Stats: waiting for the first refresh", body))
        return

    tiles = pick_tiles(stats)
    rows = (len(tiles) + 3) // 4
    gap = 16
    tile_w = (W - 2 * PAD - 3 * gap) / 4
    tile_h = 92
    top = 70

    langs = list(stats["languages"].items())
    total = sum(size for _, size in langs) or 1
    shown = langs[:5]
    other = total - sum(size for _, size in shown)
    if other > 0 and len(langs) > 5:
        shown.append(("Other", other))
    shades = [STAR, ICE, "#38BDF8", "#0EA5E9", "#0369A1", FAINT]

    bar_y = top + rows * (tile_h + gap) + 34

    # work out where each legend label sits, wrapping to a new row when the line is full
    legend = []
    lx, ly = PAD, bar_y + 38
    for name, size in shown:
        label = "%s %.1f%%" % (name, 100 * size / total)
        width = 15 + mono_width(label, 11) + 24
        if lx + width - 24 > W - PAD:
            lx, ly = PAD, ly + 24
        legend.append((lx, ly, label))
        lx += width
    height = ly + 40 if shown else bar_y - 10
    body = ['<rect width="%s" height="%s" fill="%s"/>' % (W, height, BG), heading("01", "STATS")]

    described = []
    for i, (value, label) in enumerate(tiles):
        x = PAD + (i % 4) * (tile_w + gap)
        y = top + (i // 4) * (tile_h + gap)
        text = "{:,}".format(value) if isinstance(value, int) else str(value)
        size = 34 if len(text) <= 6 else 24
        described.append("%s %s" % (label.lower(), text))
        body.append('<g class="rise" style="animation-delay:%ss">' % num(0.12 * i)
                    + '<rect x="%s" y="%s" width="%s" height="%s" rx="10" fill="none" stroke="%s"/>' % (num(x), y, num(tile_w), tile_h, LINE)
                    + '<circle class="t%d" cx="%s" cy="%s" r="1.6" fill="%s"/>' % (i % 4 + 1, num(x + tile_w - 16), y + 16, ICE)
                    + sans(x + 16, y + 50, text, size, STAR, 300)
                    + mono(x + 16, y + 74, label, 8.6, MUTED, spacing=0.6) + '</g>')

    if shown:
        bar_w = W - 2 * PAD
        body.append(mono(PAD, bar_y - 12, "WHAT THE CODE IS WRITTEN IN", 9.5, DIM, spacing=1.5))
        body.append('<clipPath id="grow"><rect x="%s" y="%s" width="0" height="10" rx="5">'
                    '<animate attributeName="width" from="0" to="%s" begin=".6s" dur="1.6s" fill="freeze" '
                    'calcMode="spline" keySplines=".2 .7 .2 1" keyTimes="0;1"/></rect></clipPath>' % (PAD, bar_y, bar_w))
        body.append('<rect x="%s" y="%s" width="%s" height="10" rx="5" fill="%s"/>' % (PAD, bar_y, bar_w, "#0B1220"))
        body.append('<g clip-path="url(#grow)">')
        x = PAD
        for i, (name, size) in enumerate(shown):
            width = bar_w * size / total
            body.append('<rect x="%s" y="%s" width="%s" height="10" fill="%s"/>' % (num(x), bar_y, num(max(width - 2, 1)), shades[i]))
            x += width
        body.append('</g>')

        for i, (x, y, label) in enumerate(legend):
            described.append(label)
            body.append('<g class="fade" style="animation-delay:%ss">' % num(1.2 + 0.12 * i)
                        + '<circle cx="%s" cy="%s" r="4" fill="%s"/>' % (num(x + 4), y - 4, shades[i])
                        + mono(x + 15, y, label, 11, MUTED) + '</g>')

    save("stats.svg", svg(W, height, "Stats: " + "; ".join(described), "".join(body)))


# ---------------------------------------------------------------
# Night sky: every day of the last year is a star
# ---------------------------------------------------------------
def sky_panel(stats, calendar):
    if not calendar:
        body = ('<rect width="%s" height="150" fill="%s"/>' % (W, BG) + heading("02", "A YEAR OF WORK AS A NIGHT SKY")
                + sans(PAD, 96, "The sky fills in with the first refresh.", 15, MUTED))
        save("sky.svg", svg(W, 150, "Night sky: waiting for the first refresh", body, GLOW))
        return

    height = 356
    rng = random.Random(len(calendar))
    first = datetime.date.fromisoformat(calendar[0]["date"])
    start = first - datetime.timedelta(days=(first.weekday() + 1) % 7)   # back to the Sunday
    weeks = (datetime.date.fromisoformat(calendar[-1]["date"]) - start).days // 7 + 1
    pitch_x = (W - 2 * PAD - 20) / max(weeks - 1, 1)
    pitch_y = 24
    top = 92

    # brightness levels come from her own busy and quiet days
    busy = sorted(d["count"] for d in calendar if d["count"] > 0)

    def level(count):
        if count == 0 or not busy:
            return 0
        rank = sum(1 for c in busy if c <= count) / len(busy)
        return 1 if rank <= 0.4 else 2 if rank <= 0.7 else 3 if rank <= 0.92 else 4

    body = ['<rect width="%s" height="%s" fill="%s"/>' % (W, height, BG), heading("02", "A YEAR OF WORK AS A NIGHT SKY")]
    body.append(mono(PAD, 66, "ONE STAR PER DAY. THE MORE I SHIPPED, THE BRIGHTER IT BURNS.", 9.5, DIM, spacing=1.2))

    points = []
    quiet = []
    bright = []
    month_marks = {}
    for day in calendar:
        date = datetime.date.fromisoformat(day["date"])
        col = (date - start).days // 7
        row = (date.weekday() + 1) % 7
        x = PAD + 10 + col * pitch_x + rng.uniform(-4, 4)
        y = top + row * pitch_y + rng.uniform(-7, 7)
        if date.day == 1:
            month_marks[(date.year, date.month)] = PAD + 10 + col * pitch_x
        lvl = level(day["count"])
        points.append((day, x, y, col, lvl))
        if lvl == 0:
            quiet.append('<circle cx="%s" cy="%s" r=".7"/>' % (num(x), num(y)))
            continue
        r = [0, 1.1, 1.6, 2.2, 3.0][lvl]
        fill = [None, ICE, ICE, STAR, STAR][lvl]
        opacity = [0, 0.55, 0.85, 1, 1][lvl]
        if lvl == 4:
            bright.append('<circle cx="%s" cy="%s" r="11" fill="url(#glow)" style="animation:pulse %ss ease-in-out infinite;'
                          'animation-delay:-%ss"/>' % (num(x), num(y), num(rng.uniform(3, 6)), num(rng.uniform(0, 5))))
        if lvl >= 2 and rng.random() < 0.6:
            bright.append('<circle class="t%d" style="animation-delay:-%ss" cx="%s" cy="%s" r="%s" fill="%s"/>'
                          % (rng.randint(1, 4), num(rng.uniform(0, 7)), num(x), num(y), r, fill))
        else:
            bright.append('<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="%s"/>' % (num(x), num(y), r, fill, opacity))

    # join her busiest days, spread across the year, into one constellation
    chosen = []
    for point in sorted(points, key=lambda p: -p[0]["count"]):
        if point[0]["count"] == 0 or len(chosen) == 7:
            break
        if all(abs(point[3] - other[3]) >= 5 for other in chosen):
            chosen.append(point)
    chosen.sort(key=lambda p: p[0]["date"])

    body.append('<g fill="%s">%s</g>' % (FAINT, "".join(quiet)))
    if len(chosen) >= 3:
        path = " ".join("%s,%s" % (num(p[1]), num(p[2])) for p in chosen)
        body.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1" stroke-opacity=".65" stroke-linejoin="round" '
                    'pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" style="animation:redraw 16s ease-in-out .8s infinite"/>'
                    % (path, ICE))
    body.append("".join(bright))

    for (year, month), x in month_marks.items():
        if x < W - PAD - 20:
            body.append(mono(x, top + 7 * pitch_y + 14, MONTHS[month - 1].upper(), 9, DIM, spacing=1))

    caption = "{:,} contributions in the last year".format(stats["contributions_year"]) if stats else ""
    best = max(calendar, key=lambda d: d["count"])
    if best["count"] > 0:
        date = datetime.date.fromisoformat(best["date"])
        caption += ". Brightest star: %d %s, with %d." % (date.day, MONTHS[date.month - 1], best["count"])
        bx, by = next((p[1], p[2]) for p in points if p[0] is best)
        body.append('<circle cx="%s" cy="%s" r="7" fill="none" stroke="%s" stroke-width=".8" class="t2"/>' % (num(bx), num(by), STAR))
    body.append(sans(PAD, height - 26, caption, 13.5, MUTED))

    save("sky.svg", svg(W, height, "A year of work as a night sky. " + caption, "".join(body), GLOW))


# ---------------------------------------------------------------
# Section titles, project cards, stack, links and footer
# ---------------------------------------------------------------
def title_panel(name, index, label, note=""):
    body = '<rect width="%s" height="70" fill="%s"/>' % (W, BG) + heading(index, label, 46)
    save(name, svg(W, 70, label.capitalize(), body))


def public_projects(profile, stats):
    """Only keep project cards whose repo is public. Cards with no repo, like the portfolio, always stay."""
    if not stats or "public_repos" not in stats:
        return profile["projects"]
    public = [name.lower() for name in stats["public_repos"]]
    return [p for p in profile["projects"] if "repo" not in p or p["repo"].lower() in public]


def project_cards(projects):
    for old in ASSETS.glob("card-*.svg"):
        old.unlink()

    height = 196
    for i, project in enumerate(projects):
        # an odd card left at the end gets the full width to itself
        alone = i == len(projects) - 1 and i % 2 == 0
        width = W if alone else W / 2
        x = EDGE if i % 2 == 0 else 12
        box_w = width - x - (EDGE if alone or i % 2 else 12)
        box = 'x="%s" y="10" width="%s" height="%s" rx="12"' % (num(x), num(box_w), height - 20)
        inner = x + 22

        body = ['<rect width="%s" height="%s" fill="%s"/>' % (num(width), height, BG)]
        body.append('<rect %s fill="#05070B" stroke="%s"/>' % (box, LINE))
        # a point of light that travels round the border
        body.append('<rect %s fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round" pathLength="1" '
                    'stroke-dasharray=".07 .93" style="animation:orbit 9s linear infinite;animation-delay:-%ss"/>'
                    % (box, ICE, num(i * 1.7)))
        body.append(mono(inner, 46, "%02d" % (i + 1), 10.5, ICE, weight=700, spacing=1))
        ax = x + box_w - 30
        body.append('<path d="M%s 46 l9 -9 m-7 0 h7 v7" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round" '
                    'stroke-linejoin="round"/>' % (num(ax), MUTED))
        body.append(sans(inner, 78, project["title"], 19, STAR, 600))
        y = 104
        for line in wrap(project["text"], 100 if alone else 46)[:3]:
            body.append(sans(inner, y, line, 13.5, MUTED))
            y += 20
        body.append(mono(inner, height - 32, "  /  ".join(project["tech"]).upper(), 9.5, ICE, spacing=0.8))

        title = "%s. %s %s." % (project["title"], project["text"], ", ".join(project["tech"]))
        save("card-%s.svg" % project["id"], svg(width, height, title, "".join(body)))


def stack_panel(profile):
    row_h = 46
    top = 78
    height = top + row_h * len(profile["stack"]) + 14
    body = ['<rect width="%s" height="%s" fill="%s"/>' % (W, height, BG), heading("04", "TOOLS I USE")]
    count = 0
    for r, group in enumerate(profile["stack"]):
        y = top + r * row_h
        quiet = r == len(profile["stack"]) - 1
        body.append(mono(PAD, y + 19, group["label"], 9.5, DIM, spacing=1.5))
        x = PAD + 140
        for item in group["items"]:
            chip_w = mono_width(item, 12) + 22
            body.append('<g class="rise" style="animation-delay:%ss">' % num(0.07 * count)
                        + '<rect x="%s" y="%s" width="%s" height="30" rx="15" fill="none" stroke="%s"/>'
                          % (num(x), y, num(chip_w), LINE if quiet else FAINT)
                        + mono(x + 11, y + 19.5, item, 12, MUTED if quiet else STAR) + '</g>')
            x += chip_w + 8
            count += 1
    title = "Tools I use. " + ". ".join("%s: %s" % (g["label"].capitalize(), ", ".join(g["items"])) for g in profile["stack"])
    save("stack.svg", svg(W, height, title, "".join(body)))


def link_tiles(profile):
    count = len(profile["links"])
    width, height = W / count, 104
    for i, link in enumerate(profile["links"]):
        # same size box in every tile, with an even gap between them
        gap = 12
        box_w = (W - 2 * (EDGE) - gap * (count - 1)) / count
        x = (EDGE) + i * (box_w + gap) - i * width
        box = 'x="%s" y="8" width="%s" height="%s" rx="12"' % (num(x), num(box_w), height - 16)
        body = ['<rect width="%s" height="%s" fill="%s"/>' % (num(width), height, BG)]
        body.append('<rect %s fill="#05070B" stroke="%s"/>' % (box, LINE))
        body.append('<rect %s fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round" pathLength="1" '
                    'stroke-dasharray=".1 .9" style="animation:orbit 7s linear infinite;animation-delay:-%ss"/>'
                    % (box, ICE, num(i * 2.3)))
        body.append(mono(x + 20, 44, link["label"], 9.5, ICE, weight=700, spacing=1.5))
        size = 13.5 if len(link["value"]) <= 20 else 11
        body.append(mono(x + 20, 70, link["value"], size, STAR))
        save("link-%s.svg" % link["id"], svg(width, height, "%s: %s" % (link["label"].capitalize(), link["value"]), "".join(body)))


def footer():
    height = 130
    rng = random.Random(8)
    # low hills on the horizon, drawn from a fixed set of points so they never change
    hills = "M0 104 L70 92 L150 100 L240 78 L330 96 L420 84 L520 100 L610 80 L700 94 L790 86 L880 100 L880 160 L0 160 Z"
    body = ['<rect y="-30" width="%s" height="%s" rx="18" fill="%s"/>' % (W, height + 30, BG)]
    body.append(starfield(rng, 14, W, 30))            # above the line of text
    body.append(starfield(rng, 30, W, 86, top=56))    # and below it
    body.append('<clipPath id="round"><rect y="-30" width="%s" height="%s" rx="18"/></clipPath>' % (W, height + 30))
    body.append('<g clip-path="url(#round)"><ellipse cx="%s" cy="118" rx="%s" ry="46" fill="url(#dawn)"/>'
                '<path d="%s" transform="scale(%s 1)" fill="#05070B" stroke="%s" stroke-width="1"/></g>' % (num(W / 2), num(W / 2 - 20), hills, num(W / 880), LINE))
    body.append(mono(W / 2, 46, "THE STATS AND THE NIGHT SKY REDRAW THEMSELVES EVERY DAY FROM LIVE GITHUB DATA",
                     9, DIM, anchor="middle", spacing=1.4))
    defs = ('<radialGradient id="dawn"><stop offset="0" stop-color="%s" stop-opacity=".22"/>'
            '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (ICE, ICE))
    save("footer.svg", svg(W, height, "The stats and the night sky redraw themselves every day from live GitHub data", "".join(body), defs))


def write_readme(profile, projects):
    """The README is only a stack of the panels, so it is rebuilt to match the cards that were drawn."""
    def image(name, alt, width="100%"):
        return '<img src="./assets/%s" width="%s" align="top" alt="%s">' % (name, width, escape(alt, {'"': "&quot;"}))

    lines = ['<p align="center">']
    lines.append(image("header.svg", "%s. %s. %s" % (profile["name"], ". ".join(profile["typed_lines"]), " ".join(profile["about"]))))
    lines.append(image("stats.svg", "GitHub stats, redrawn daily from live data"))
    lines.append(image("sky.svg", "A year of contributions drawn as a night sky, one star per day"))
    lines.append(image("projects.svg", "Things I've built"))
    for i in range(0, len(projects), 2):
        pair = projects[i:i + 2]
        size = "50%" if len(pair) == 2 else "100%"
        lines.append("".join('<a href="%s">%s</a>' % (p["url"], image("card-%s.svg" % p["id"],
                     "%s. %s %s." % (p["title"], p["text"], ", ".join(p["tech"])), size)) for p in pair))
    if profile.get("stack"):
        lines.append(image("stack.svg", "Tools I use. " + " ".join(
            "%s: %s." % (g["label"].capitalize(), ", ".join(g["items"])) for g in profile["stack"])))
    lines.append(image("links.svg", "Find me"))
    lines.append("".join('<a href="%s">%s</a>' % (l["url"], image("link-%s.svg" % l["id"],
                 "%s: %s" % (l["label"].capitalize(), l["value"]), "33.33%")) for l in profile["links"]))
    lines.append(image("footer.svg", "The stats and the night sky redraw themselves every day from live GitHub data"))
    lines.append("</p>")
    (ROOT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def load(name):
    path = DATA / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def main():
    profile = json.loads((HERE / "profile.json").read_text(encoding="utf-8"))
    stats = load("stats.json")
    calendar = load("calendar.json")

    header(profile)
    stats_panel(stats)
    sky_panel(stats, calendar)
    title_panel("projects.svg", "03", "THINGS I'VE BUILT")
    projects = public_projects(profile, stats)
    project_cards(projects)
    # the tools panel is optional: it is only drawn if profile.json has a "stack" list
    has_stack = bool(profile.get("stack"))
    if has_stack:
        stack_panel(profile)
    elif (ASSETS / "stack.svg").exists():
        (ASSETS / "stack.svg").unlink()
    title_panel("links.svg", "05" if has_stack else "04", "FIND ME")
    link_tiles(profile)
    footer()
    write_readme(profile, projects)
    print("Drew the panels into", ASSETS)


if __name__ == "__main__":
    main()
