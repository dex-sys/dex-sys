"""Easter eggs for room.py. Reading this file spoils them, so consider closing it now.

Each egg has a zone, a condition and a drawing. At most one egg per zone shows at a time,
except on the desk, which holds three. None of them is part of the CTF.
"""
import datetime, random

def go(art, x0, y0, x1, y1, dur, begin=0):
    """Moves a drawing in a straight line, forever"""
    return (f'<g>{art}<animateTransform attributeName="transform" type="translate" from="{x0} {y0}" to="{x1} {y1}" '
            f'dur="{dur}s" begin="-{begin}s" repeatCount="indefinite"/></g>')
def at(art, x, y): return f'<g transform="translate({x} {y})">{art}</g>'
def bob(art, x, y, d=3, dy=5):
    return (f'<g>{art}<animateTransform attributeName="transform" type="translate" values="{x} {y};{x} {y+dy};{x} {y}" dur="{d}s" repeatCount="indefinite"/></g>')
def txt(s, x, y, size, fill, extra=""):
    return f'<text x="{x}" y="{y}" text-anchor="middle" style="font:bold {size}px ui-monospace,monospace" fill="{fill}" {extra}>{s}</text>'

class Now:
    """What the conditions can look at"""
    def __init__(s, w, kind):
        s.t = datetime.datetime.fromisoformat(w["time"]); s.md = (s.t.month, s.t.day); s.h = s.t.hour; s.wd = s.t.weekday()
        s.night = w["phase"] == "night"; s.day = w["phase"] == "day"; s.k = kind; s.wind = w["wind"]; s.temp = w["temp"]
        s.dry = kind in ("clear", "part"); s.moon = moon(s.t); s.full = abs(s.moon - .5) < .035
        s.xmas = s.md >= (12, 8) or s.md <= (1, 6); s.fri13 = s.t.day == 13 and s.wd == 4
        s.fools = s.md in ((4, 1), (12, 28)); s.sysadmin = s.t.month == 7 and s.wd == 4 and s.t.day > 24
        s.coder = s.t.timetuple().tm_yday == 256
        s.nye = s.md == (12, 31) and s.h >= 17 or s.md == (1, 1) and s.h < 4
    def luck(s, name, p): return random.Random(f"{name}{s.t:%Y%m%d%H}").random() < p

def moon(t):
    """0 new, .5 full"""
    return ((t - datetime.datetime(2000, 1, 6, 18, 14)).total_seconds() / 86400 / 29.530588853) % 1

def moon_svg(p, x, y, r, dark):
    import math
    k = math.cos(2 * math.pi * p) * r; right = p < .5
    limb = f"A{r} {r} 0 0 {1 if right else 0} 0 {r}"; term = f"A{abs(k):.1f} {r} 0 0 {int((k > 0) != right)} 0 {-r}"
    return at(f'<circle r="{r}" fill="{dark}"/><path d="M0 {-r}{limb}{term}z" fill="#f1ecd2"/>', x, y)

BIRD = '<path d="M0 0q5-6 9 0q4-6 9 0" fill="none" stroke="#25364a" stroke-width="1.8"/>'
HEART = '<path d="M0 6C-14-4-7-13 0-6C7-13 14-4 0 6z" fill="#ff5d7d"/>'
BAT = '<path d="M0 0q-6-8-15-4q5 2 5 8q5-3 10 3q5-6 10-3q0-6 5-8q-9-4-15 4z" fill="#0a0714"/>'
STAR = '<path d="M0 0l-46-17" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/><circle r="1.8" fill="#fff"/>'
CAMEL = '<path d="M0 0v-13q3-9 8-3q4-9 9 0q3 3 5-2l3-7h6v4h-4l-4 11v10h-2v-9h-14l-3 0v9z"/><path d="M7-18l2-9h4l2 9zM9-30h4v3h-4z"/>'

def shooting():
    o = ""
    for i, (x, y) in enumerate(((150, 60), (300, 50), (220, 90), (400, 75))):
        o += f'<g opacity="0">{STAR}<animateTransform attributeName="transform" type="translate" from="{x-90} {y-33}" to="{x+20} {y+8}" dur="5s" begin="-{i*1.3}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.08;.2;1" dur="5s" begin="-{i*1.3}s" repeatCount="indefinite"/></g>'
    return o.replace(' to="', ' to="')

# name: (condition, probability, drawing). The first match in a shuffled list wins; probability 1 goes first.
SKY = {
 "santa": (lambda n: n.md in ((12, 24), (12, 25)) and n.night, 1, lambda n: go('<g fill="#c0392b"><path d="M0 0q2 10 12 10h22q8 0 8-12h-6l-4 4h-18l-4-8z"/><circle cx="18" cy="-9" r="5" fill="#f3d3b8"/><path d="M12-11l8-10 4 10z"/></g><path d="M42 0h70" stroke="#d9b26a"/><g fill="#6b4a2f"><path d="M58 2h14l4-8 5 1-4 10v7h-2v-6h-13v6h-2zM86 2h14l4-8 5 1-4 10v7h-2v-6h-13v6h-2z"/></g><circle cx="110" cy="-4" r="2.4" fill="#ff3b3b"/>', -90, 110, 460, 60, 16, 7)),
 "bats": (lambda n: (10, 25) <= n.md <= (10, 31) and not n.day, 1, lambda n: "".join(go(BAT, 460, 60 + i * 13, 0, 110 - i * 14, 9 + i, i * 2.2) for i in range(5))),
 "perseids": (lambda n: (8, 10) <= n.md <= (8, 13) and n.night and n.dry, 1, lambda n: shooting()),
 "rocket": (lambda n: n.md in ((4, 12), (7, 20)), 1, lambda n: go('<path d="M0-24q9 10 7 26h-14q-2-16 7-26z" fill="#eef2f5"/><circle cy="-8" r="3" fill="#3d8fd6"/><path d="M-7-4l-6 9 6-2zM7-4l6 9-6-2z" fill="#d9483b"/><path d="M-4 3h8l-4 16z" fill="#ffb43b"/>', 306, 240, 306, 10, 7, 3)),
 "deathstar": (lambda n: n.md == (5, 4), 1, lambda n: at('<circle r="24" fill="#8d949c"/><path d="M-24 0h48" stroke="#5b626a" stroke-width="2.5"/><circle cx="-8" cy="-10" r="6.5" fill="#6d747c"/><circle cx="-8" cy="-10" r="2" fill="#4a5057"/>', 150, 80) + go('<path d="M0 0h16" stroke="#59ff6a" stroke-width="2"/>', 170, 72, 440, 60, 1.4)),
 "hearts": (lambda n: n.md == (2, 14), 1, lambda n: "".join(go(HEART, 80 + i * 62, 270, 95 + i * 60, 20, 8 + i % 3, i * 2.3) for i in range(6))),
 "cow": (lambda n: n.wind >= 60, 1, lambda n: go('<g><rect x="-16" y="-9" width="30" height="16" rx="5" fill="#fff"/><path d="M-10-9h9v8h-9zM4-2h8v7h-8z" fill="#222"/><rect x="12" y="-13" width="12" height="10" rx="3" fill="#fff"/><path d="M20-7h5v4h-5z" fill="#f3a5a5"/><path d="M-13 7v8M-6 7v8M4 7v8M11 7v8" stroke="#fff" stroke-width="3"/><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="3s" repeatCount="indefinite"/></g>', 10, 120, 470, 75, 6, 3)),
 "rainbow": (lambda n: n.k == "rain" and not n.night, .3, lambda n: '<g fill="none" stroke-width="5" opacity=".5">' + "".join(f'<path d="M{70+i*5} 222a{165-i*5} {150-i*5} 0 0 1 {330-i*10} 0" stroke="{c}"/>' for i, c in enumerate(("#ff5c5c", "#ffa94d", "#ffe066", "#69db7c", "#4dabf7", "#9775fa"))) + '</g>'),
 "ufo": (lambda n: n.night, .07, lambda n: bob('<path d="M-9 6L-26 84H26L9 6z" fill="#b8ffcf" opacity=".25"/><ellipse rx="26" ry="8" fill="#9aa7b5"/><path d="M-11-5a11 11 0 0 1 22 0z" fill="#9fe8ff"/><g class="tw" fill="#ff6"><circle cx="-15" cy="1" r="2"/><circle cy="3" r="2"/><circle cx="15" cy="1" r="2"/></g>', 125, 78, 4)),
 "iss": (lambda n: n.night and n.dry, .12, lambda n: go('<path d="M-7 0h14M-6-4v8M6-4v8" stroke="#e8f0ff" stroke-width="2"/><circle r="2" fill="#fff"/>', 20, 100, 450, 48, 24, 9)),
 "wish": (lambda n: n.night and n.dry, .1, lambda n: shooting()),
 "signal": (lambda n: n.night and n.k in ("cloud", "part", "rain"), .06, lambda n: '<path d="M203 100L118 62L166 48z" fill="#ffeaa0" opacity=".18"/><ellipse cx="140" cy="62" rx="32" ry="18" fill="#ffeaa0" opacity=".85"/>' + txt("0x", 140, 67, 16, "#1b1b1b")),
 "balloon": (lambda n: not n.night and n.dry and n.wind < 30, .12, lambda n: go('<path d="M0-26a18 18 0 0 1 18 18q0 11-13 22h-10Q-18 3-18-8A18 18 0 0 1 0-26z" fill="#e4572e"/><path d="M0-26q9 8 9 18t-6 22h-6Q-9 2-9-8t9-18z" fill="#ffd35c"/><path d="M-4 14v6M4 14v6" stroke="#7a5230"/><rect x="-5" y="20" width="10" height="7" fill="#7a5230"/>', 20, 120, 460, 70, 60, 14)),
 "banner": (lambda n: n.day and n.k != "storm", .08, lambda n: go('<path d="M100 0h26q8 0 8 4t-8 4h-24l-6-12h5z" fill="#eef2f5"/><path d="M110 4l-8 10h7l9-10z" fill="#d9483b"/><path d="M86 4h14" stroke="#555"/><rect x="0" y="-5" width="88" height="17" fill="#fff"/>' + txt("hello, world", 44, 7, 11, "#d9483b"), -140, 68, 450, 62, 22, 9)),
 "birds": (lambda n: not n.night and n.k != "storm", .2, lambda n: go("".join(at(BIRD, x, y) for x, y in ((0, 0), (-18, 9), (-18, -9), (-36, 18), (-36, -18))), 30, 95, 480, 75, 20, 8)),
 "paperplane": (lambda n: not n.night, .08, lambda n: go('<path d="M0 0l30-11-20 18-1 8-3-9z" fill="#fff" stroke="#9ab" stroke-width=".8"/>', 20, 130, 460, 60, 9, 4)),
 "dragon": (lambda n: True, .012, lambda n: go('<path d="M0 0q14-12 28 0t28 0q8-8 18-6l-4 5 8 3q-10 6-18 4q-16 14-32 2t-28 2zM24-2l8-24 12 22z" fill="#2f8f5b"/><path d="M78 3l24-4-22 10z" fill="#ff9d3b" class="tw"/>', -110, 85, 460, 70, 13, 6)),
}
CITY = {
 "bonfire": (lambda n: n.md == (6, 23) and not n.day, 1, lambda n: at('<g class="tw"><path d="M-12 0q-4-16 6-24q0 8 5 9q2-9 0-17q14 12 12 32z" fill="#ff8a2b"/><path d="M-5 0q-2-9 5-14q5 6 5 14z" fill="#ffe066"/></g><path d="M-14 1l28-5M-14-4l28 5" stroke="#6b4527" stroke-width="3"/>', 246, 223)),
 "werewolf": (lambda n: n.full and n.night, 1, lambda n: at('<path d="M0 0v-9q1-8 7-11l3-9 3 1 1-5 3 5-1 8q-3 5-3 11v9z" fill="#000" stroke="#5a6b8c" stroke-width=".7"/>' + txt("awoo", 24, -26, 8, "#9fb2d6", 'class="tw"'), 76, 166)),
 "kaiju": (lambda n: True, .025, lambda n: bob('<path d="M0 60V20q0-10 5-14l-3-12q8-10 22-6l5 8-12 3q3 8 1 13q10 4 14 0l2 4q-6 7-15 5v39z" fill="#2c5a45"/><path d="M0 24l-7 3 7 5-8 4 8 5-8 4 8 5" fill="#1d3f30"/><circle cx="14" cy="-7" r="1.8" fill="#ff4a4a"/>', 312, 153, 5, 3)),
 "ape": (lambda n: True, .02, lambda n: at('<g fill="#33261f" stroke="#7a6353" stroke-width=".7"><circle cx="2" cy="-16" r="5"/><path d="M-4 4q-3-13 5-15q9 1 7 15zM7-9l5-13 4 1-5 15z"/></g>', 203, 122) + go(BIRD, 160, 88, 250, 84, 5)),
 "crane": (lambda n: n.day and n.wd < 5, .12, lambda n: at('<path d="M0 0v-62M-16-54h62M0-62l40 8M0-62l-14 8M34-54v18" stroke="#e0a030" stroke-width="2.4" fill="none"/><rect x="28" y="-36" width="12" height="8" fill="#b5651d"/>', 84, 166)),
}
RIVER = {
 "kings": (lambda n: n.md in ((1, 5), (1, 6)), 1, lambda n: go(f'<g fill="#c9a45a">{at(CAMEL, 0, 0)}{at(CAMEL, 42, 0)}{at(CAMEL, 84, 0)}</g>', -120, 223, 440, 223, 40, 18)),
 "nessie": (lambda n: True, .03, lambda n: bob('<path d="M0 10q0-26 10-28q9 0 9 7h-8q-3 2-2 21zM26 10q9-16 18 0zM52 10q8-12 15 0z" fill="#2f7d5c"/><circle cx="13" cy="-13" r="1.4" fill="#fff"/>', 130, 242)),
 "shark": (lambda n: True, .05, lambda n: go('<path d="M0 0q4-16 17-18q-4 10 1 18z" fill="#55626e"/><path d="M-10 1h40" stroke="#fff" opacity=".6"/>', 440, 246, 10, 246, 15, 6)),
 "whale": (lambda n: True, .03, lambda n: bob('<path d="M0 8q2-19 24-19q18 0 24 11q5 1 8-9q6 0 8-3q0 12-8 20z" fill="#3f5f80"/><circle cx="12" cy="0" r="1.6" fill="#fff"/><path class="tw" d="M22-12v-9M22-19q-6-7-9 0M22-19q6-7 9 0" stroke="#d6efff" stroke-width="2" fill="none"/>', 140, 244, 4)),
 "kraken": (lambda n: n.k in ("storm", "fog", "rain"), .06, lambda n: "".join(bob('<path d="M0 14q-6-18 4-27q8-9 13-2q1 6-5 5q-6 7-2 24z" fill="#8c3f6d"/>', x, 244, 2 + i * .5) for i, x in enumerate((150, 182, 290)))),
 "ducks": (lambda n: not n.night, .14, lambda n: go("".join(at(f'<g transform="scale({s})"><path d="M0 0q1-7 9-6q7 1 9-4a5 5 0 1 1 7 5q0 9-10 9q-13 0-15-4z" fill="#ffd84d"/><path d="M26-9l6 2-6 1z" fill="#ff8a2b"/></g>', x, 0) for x, s in ((60, 1), (36, .6), (18, .6), (0, .6))), 0, 242, 440, 242, 50, 21)),
 "paperboat": (lambda n: True, .1, lambda n: go('<path d="M0 0h36l-7 10h-22zM18-15l9 15h-18z" fill="#fff" stroke="#9ab" stroke-width=".8"/>', 0, 236, 440, 238, 38, 16)),
 "bottle": (lambda n: True, .07, lambda n: bob('<g transform="rotate(-18)"><rect width="20" height="9" rx="3" fill="#7fd3a8" opacity=".85"/><rect x="20" y="2.5" width="8" height="4" fill="#7fd3a8"/><rect x="27" y="2" width="3" height="5" fill="#a5713b"/><rect x="4" y="2" width="12" height="5" fill="#fff4d0"/></g>', 160, 240)),
 "submarine": (lambda n: True, .04, lambda n: go('<path d="M0 0v-15h9v-5M9-20h5" stroke="#4d5a66" stroke-width="3" fill="none"/><path d="M-10 1h32" stroke="#fff" opacity=".6"/>', 440, 248, 10, 248, 32, 12)),
}
SILL = {
 "pumpkin": (lambda n: (10, 20) <= n.md <= (10, 31), 1, lambda n: at('<ellipse cy="-14" rx="21" ry="15" fill="#ee7a1f"/><path d="M-2-28q0-7 6-8" stroke="#4c7a34" stroke-width="4" fill="none"/><g fill="#ffe066" class="tw"><path d="M-11-16l4-6 4 6zM3-16l4-6 4 6zM-12-10h24l-5 6-3-3-4 3-4-3-3 3z"/></g>', 285, 258)),
 "bookrose": (lambda n: n.md == (4, 23), 1, lambda n: at('<rect x="-20" y="-8" width="40" height="8" fill="#365f91"/><rect x="-17" y="-15" width="36" height="7" fill="#c0392b"/><path d="M-8-16q14-8 26-18" stroke="#3f8f4f" stroke-width="2" fill="none"/><circle cx="20" cy="-35" r="6" fill="#e23b4e"/>', 285, 258)),
 "penguin": (lambda n: n.md == (8, 25), 1, lambda n: at('<ellipse cy="-17" rx="12" ry="17" fill="#1c1f26"/><ellipse cy="-13" rx="8" ry="12" fill="#fff"/><circle cx="-4" cy="-27" r="2.4" fill="#fff"/><circle cx="4" cy="-27" r="2.4" fill="#fff"/><path d="M-4-23h8l-4 5zM-11 0h9l-3-4zM2 0h9l-6-4z" fill="#ffa726"/>', 285, 258)),
 "snowman": (lambda n: n.k == "snow", 1, lambda n: at('<circle cy="-11" r="11" fill="#fff"/><circle cy="-28" r="8" fill="#fff"/><path d="M-6-35h12v-9h-12zM-10-35h20" fill="#222" stroke="#222" stroke-width="2"/><path d="M0-28l10 2-10 1z" fill="#ff8a2b"/><circle cx="-3" cy="-30" r="1.2"/><circle cx="3" cy="-30" r="1.2"/>', 285, 258)),
 "ghost": (lambda n: n.k == "fog" or n.md == (11, 1), .5, lambda n: bob('<path d="M-13 0v-22a13 13 0 0 1 26 0v22l-5-5-4 5-4-5-4 5-4-5z" fill="#fff" opacity=".85"/><circle cx="-4" cy="-22" r="2"/><circle cx="5" cy="-22" r="2"/>', 285, 252)),
 "pigeon": (lambda n: n.k != "storm" and not n.night, .15, lambda n: bob('<path d="M-18-6q8-12 20-10q0-9 7-9q7 1 5 10q-2 13-14 13h-6z" fill="#8a97a8"/><path d="M-10-7q8-5 14 0q-6 6-14 0z" fill="#6a7787"/><circle cx="10" cy="-20" r="1.3" fill="#ff7a2b"/><path d="M15-19l5 2-5 1z" fill="#ddd"/><path d="M-2-2v3M3-2v3" stroke="#e06a5a"/>', 285, 256, 1.6, 1)),
 "cactus": (lambda n: True, .1, lambda n: at('<path d="M0-12v-26M0-22h-9v-8M0-18h9v-9" stroke="#3f9b5a" stroke-width="7" stroke-linecap="round" fill="none"/><path d="M-11-13h22l-3 13h-16z" fill="#c4683f"/><circle cx="0" cy="-43" r="3.4" fill="#ff7ab0"/>', 285, 258)),
 "gnome": (lambda n: True, .05, lambda n: at('<path d="M-9 0v-15h18v15z" fill="#3b6fb0"/><circle cy="-19" r="6" fill="#f3cfae"/><path d="M-8-22L0-44 8-22z" fill="#d9362b"/><path d="M-7-18q7 20 14 0q-7 5-14 0z" fill="#fff"/>', 285, 258)),
 "dino": (lambda n: True, .06, lambda n: at('<path d="M0 0v-7h-5v-9h-4v-8h3v5h7v-14h16v8h-8v4h5v3h-5v9h-3v9h-3v-6h-2v6z" fill="#7d8b99"/><rect x="4" y="-31" width="2" height="2" fill="#111"/>', 285, 258)),
}
DESK = {   # drawn standing on y=0, up to 28 px tall
 "grapes": (lambda n: n.nye or n.md == (12, 31), 1, lambda n: '<g fill="#a8d05a" stroke="#7da33a" stroke-width=".7">' + "".join(f'<circle cx="{x}" cy="{y}" r="4"/>' for x, y in ((-9, -5), (-3, -5), (3, -5), (9, -5), (-7, -10), (-1, -10), (5, -10), (11, -9), (-4, -15), (2, -15), (7, -15), (0, -20))) + '</g><path d="M-18-2h38l-5 5h-28z" fill="#eee"/>'),
 "champagne": (lambda n: n.nye or n.md == (1, 1), 1, lambda n: '<path d="M-8-27h12l-3 13h-6zM-3-14v12M-7-1h9" stroke="#dfe9f2" fill="#ffe08a"/><path d="M8-27h12l-3 13h-6zM14-14v12M10-1h9" stroke="#dfe9f2" fill="#ffe08a"/>'),
 "roscon": (lambda n: n.md in ((1, 5), (1, 6)), 1, lambda n: '<ellipse cy="-6" rx="21" ry="8" fill="#c98a45"/><ellipse cy="-8" rx="8" ry="3" fill="#3a2a22"/><g><circle cx="-14" cy="-8" r="2" fill="#e23b4e"/><circle cx="13" cy="-9" r="2" fill="#3fae5a"/><circle cx="4" cy="-3" r="2" fill="#e23b4e"/><circle cx="-5" cy="-12" r="1.6" fill="#fff"/></g>'),
 "gift": (lambda n: (12, 24) <= n.md <= (12, 26), 1, lambda n: '<rect x="-13" y="-20" width="26" height="20" fill="#c0392b"/><path d="M0-20v20M-13-11h26" stroke="#ffd35c" stroke-width="4"/><path d="M0-20q-12-8-9 0zM0-20q12-8 9 0z" fill="#ffd35c"/>'),
 "pie": (lambda n: n.md == (3, 14), 1, lambda n: '<path d="M-20-10h40l-6 10h-28z" fill="#b9c0c8"/><path d="M-22-10q22-17 44 0z" fill="#d99a4e"/>' + txt("π", 0, -10, 12, "#7a4a1c")),
 "towel": (lambda n: n.md == (5, 25), 1, lambda n: '<rect x="-20" y="-13" width="40" height="13" rx="4" fill="#5cb8ff"/><path d="M-20-7h40" stroke="#fff" stroke-width="2"/>' + txt("42", 0, -15, 9, "#fff")),
 "cake": (lambda n: n.sysadmin or n.coder, 1, lambda n: '<rect x="-17" y="-14" width="34" height="14" fill="#f5c6d6"/><path d="M-17-10q4 5 8 0t9 0 9 0 8 0v-5h-34z" fill="#fff"/><path d="M0-15v-7" stroke="#5cb8ff" stroke-width="3"/><circle class="tw" cy="-25" r="2.4" fill="#ffb43b"/>'),
 "pizza": (lambda n: n.wd == 4 and n.h >= 19, 1, lambda n: '<rect x="-23" y="-6" width="46" height="6" fill="#d8b98a"/><path d="M-14-7L0-26 14-7z" fill="#ffcf5c"/><path d="M-15-6h30" stroke="#c98a45" stroke-width="4"/><circle cx="-3" cy="-11" r="2.6" fill="#d9362b"/><circle cx="4" cy="-14" r="2.2" fill="#d9362b"/>'),
 "cans": (lambda n: n.h < 6, .6, lambda n: '<g fill="#1f6f4a" stroke="#9adbb8"><rect x="-17" y="-20" width="10" height="20" rx="2"/><rect x="-4" y="-20" width="10" height="20" rx="2"/></g><rect x="9" y="-9" width="19" height="9" rx="2" fill="#1f6f4a" stroke="#9adbb8"/>'),
 "fan": (lambda n: n.temp >= 32, 1, lambda n: '<path d="M0-14v12M-9 0h18" stroke="#c5ced8" stroke-width="3"/><circle cy="-16" r="11" fill="none" stroke="#c5ced8"/><g transform="translate(0 -16)"><path d="M0 0q-3-9 3-10zM0 0q10 1 8 7zM0 0q-6 8-10 3z" fill="#7fc4ff"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur=".5s" repeatCount="indefinite"/></path></g>'),
 "duck": (lambda n: True, .2, lambda n: '<path d="M-14-6q1-9 11-8q-3-12 7-12q9 1 7 11q4 14-10 15q-13 0-15-6z" fill="#ffd84d"/><path d="M11-20l8 2-8 3z" fill="#ff8a2b"/><circle cx="6" cy="-20" r="1.5"/>'),
 "usb": (lambda n: True, .1, lambda n: '<rect x="-14" y="-10" width="22" height="10" rx="2" fill="#333c4a"/><rect x="8" y="-8" width="8" height="6" fill="#c5ced8"/>' + txt("free!", -3, -13, 8, "#f6df7a")),
 "cube": (lambda n: True, .1, lambda n: "".join(f'<rect x="{-11+i%3*7.5}" y="{-22+i//3*7.5}" width="6.6" height="6.6" fill="{c}"/>' for i, c in enumerate(("#e23b4e", "#ffd35c", "#3fae5a", "#4dabf7", "#e23b4e", "#fff", "#ff8a2b", "#3fae5a", "#4dabf7")))),
 "console": (lambda n: True, .1, lambda n: '<rect x="-9" y="-28" width="18" height="28" rx="2" fill="#c9c6bd"/><rect x="-6" y="-25" width="12" height="10" fill="#8bac3f"/><path d="M-5-8h5M-2.5-10.500v5" stroke="#333" stroke-width="1.8"/><circle cx="4" cy="-9" r="1.7" fill="#a3255e"/>'),
 "d20": (lambda n: True, .08, lambda n: '<path d="M0-26l12 7v13L0 0l-12-6v-13z" fill="#7b4bc4" stroke="#c9a8ff"/><path d="M-8-9L0-22 8-9z" fill="#9365dd" stroke="#c9a8ff"/>' + txt("20" if n.t.day % 2 else "1", 0, -11, 7, "#fff")),
 "floppy": (lambda n: True, .1, lambda n: '<rect x="-12" y="-24" width="24" height="24" fill="#2b5ea8"/><rect x="-6" y="-24" width="12" height="8" fill="#c5ced8"/><rect x="-8" y="-12" width="16" height="12" fill="#fff"/>' + txt("1.44", 0, -4, 6, "#333")),
 "robot": (lambda n: True, .07, lambda n: '<rect x="-9" y="-13" width="18" height="11" fill="#9aa7b5"/><rect x="-7" y="-24" width="14" height="10" rx="2" fill="#c5ced8"/><g class="tw" fill="#36e2a0"><circle cx="-3" cy="-19" r="1.8"/><circle cx="3" cy="-19" r="1.8"/></g><path d="M0-24v-4M-5-2v2M5-2v2" stroke="#9aa7b5" stroke-width="2"/>'),
 "banana": (lambda n: True, .05, lambda n: '<path d="M-17-13q6 16 30 7l2-4-3-2q-16 5-26-4z" fill="#ffe04d" stroke="#a8862a" stroke-width=".8"/>'),
 "locks": (lambda n: True, .1, lambda n: '<path d="M-7-13v-5a6 6 0 0 1 12 0v5" fill="none" stroke="#c5ced8" stroke-width="3"/><rect x="-11" y="-14" width="20" height="14" rx="2" fill="#d9a520"/><circle cx="-1" cy="-8" r="2" fill="#4a3a10"/><path d="M0-7l22 5M0-8l24-3" stroke="#dfe6ee" stroke-width="1.4"/>'),
 "potion": (lambda n: True, .06, lambda n: '<path d="M-3-24h6v8l8 11q1 5-4 5h-14q-5 0-4-5l8-11z" fill="#dff" opacity=".5"/><path d="M-7-9h14l4 5q0 4-4 4h-14q-4 0-4-4z" fill="#c04de0"/><circle class="tw" cx="1" cy="-5" r="1.6" fill="#fff"/>'),
}
JOKES = ["rm -rf /  # nice try", "sudo make coffee", ":wq  # finally out of vim", "ping 127.0.0.1  # home", "git push --force  # sorry", "chmod 777 life", "echo works on my machine",
 "sl  # choo choo", "cat /dev/brain  # empty", "exit 0  # just kidding", "nc -lvnp 1337", "sleep 8h  # timed out", "alias yes=no", "grep -r meaning ./life", "nmap localhost  # hi me",
 "xyzzy  # nothing happens", "make coffee  # no rule", "whoami  # who asked?", "tar -xvf  # got it right!", "git blame  # it was me", "history -c  # what history?",
 "hexdump -C feelings", "fortune | cowsay", "curl parrot.live", "uptime  # too long", "strings cat.jpg  # meow", "ssh root@moon  # refused"]
def joke(n):
    for ok, s in ((n.nye, "date  # happy new year!"), (n.fools, "rm -rf /  # done :)"), (n.md == (3, 14), "bc  # 3.14159265358979"), (n.md == (5, 4), "force --be-with you"),
                  (n.md == (5, 25), "echo 42  # don't panic"), (n.coder, "date +%j  # day 256, 2^8"), (n.sysadmin, "thank --your sysadmin"), (n.md == (2, 29), "cal  # day not found"),
                  (n.fri13, "echo it's fine  # 13"), (n.md == (8, 25), "uname  # happy bday Linux"), ((10, 25) <= n.md <= (10, 31), "kill -9 zombies"), (n.xmas and n.t.month == 12 and n.h % 3 == 0, "apt install santa"),
                  (n.h == 13 and n.t.day % 3 == 0, "echo 1337 o'clock"), (n.h in (3, 4, 5), "echo go to sleep"), (n.wd == 4 and n.h >= 15, "deploy  # it's friday. no"), (n.wd == 0 and n.h < 11, "systemctl start monday")):
        if ok: return s
    return random.Random(f"joke{n.t:%Y%m%d%H}").choice(JOKES)

ZONES = {"sky": (SKY, 1), "city": (CITY, 1), "river": (RIVER, 1), "sill": (SILL, 1), "desk": (DESK, 3)}
def pick(n, force=None):
    """{zone: [drawings]} for this hour. force: names to show instead, for previews."""
    out = {}
    for zone, (eggs, limit) in ZONES.items():
        names = list(eggs); random.Random(f"{zone}{n.t:%Y%m%d%H}").shuffle(names); names.sort(key=lambda x: eggs[x][1] != 1)
        names = [x for x in names if (x in force if force is not None else eggs[x][0](n) and (eggs[x][1] == 1 or n.luck(x, eggs[x][1])))][:limit]
        out[zone] = [eggs[x][2](n) for x in names]
    return out

def cat(n):
    """The cat dresses for the occasion"""
    col = "#15161c" if n.fri13 or n.md == (10, 31) else "#e39a4b"; eye = "#ffe066" if col == "#15161c" else "#222"
    edge = 'stroke="#59607a" stroke-width=".8"' if col == "#15161c" else ""
    o = (f'<path class="ta" d="M372 254q26 4 24-22" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round"/><g fill="{col}" {edge}><path d="M334 259q-4-40 18-42 24 2 24 42z"/><path d="M336 203l1-17 11 9zM362 203l-1-17-11 9z"/><circle cx="349" cy="208" r="14"/></g>')
    if n.h < 7: o += '<path d="M341 208q3 3 6 0M351 208q3 3 6 0" stroke="#222" stroke-width="1.5" fill="none"/>' + txt("z", 370, 196, 10, "#fff", 'class="tw"') + txt("Z", 380, 186, 13, "#fff", 'class="tw"')
    elif n.temp >= 28 and n.day: o += '<path d="M338 203h23v4q-2 5-6 4t-5-5q-1 5-5 5t-6-4z" fill="#111"/>'
    else: o += f'<g fill="{eye}"><circle cx="344" cy="207" r="1.8"/><circle cx="354" cy="207" r="1.8"/></g>'
    o += '<path d="M347 211h4l-2 2.500z" fill="#c2555a"/>'
    if n.temp <= 5: o += '<path d="M337 219q12 7 25 0v6q-12 6-25 0zM356 223l5 16h-7l-3-14z" fill="#d9483b"/>'
    if n.xmas: o += '<path d="M337 197q4-20 20-19l9 9-9-1 5 11z" fill="#d9362b"/><rect x="335" y="194" width="28" height="5" rx="2.500" fill="#fff"/><circle cx="367" cy="188" r="3.500" fill="#fff"/>'
    if n.nye: o += '<path d="M362 213l16-4" stroke="#ffd35c" stroke-width="3"/>'
    return o
