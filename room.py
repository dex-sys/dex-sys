#!/usr/bin/env python3
"""Draws assets/room.svg: a desk by a window showing the current weather. Standard library only.

The location comes from the LAT and LON environment variables (repository secrets), never from this file."""
import json, os, random, sys, urllib.request
import eggs
W, H = 860, 330
WX, WY, WW, WH = 40, 34, 390, 226          # window glass

def fetch():
    u = (f"https://api.open-meteo.com/v1/forecast?latitude={os.environ["LAT"]}&longitude={os.environ["LON"]}&timezone=auto&forecast_days=1"
         "&current=temperature_2m,weather_code,wind_speed_10m,cloud_cover&daily=sunrise,sunset")
    with urllib.request.urlopen(u, timeout=20) as r: d = json.load(r)
    c = d["current"]; m = lambda s: int(s[11:13]) * 60 + int(s[14:16])
    t, up, dn = m(c["time"]), m(d["daily"]["sunrise"][0]), m(d["daily"]["sunset"][0])
    phase = "dusk" if min(abs(t - up), abs(t - dn)) <= 40 else "day" if up < t < dn else "night"
    return dict(temp=c["temperature_2m"], code=c["weather_code"], wind=c["wind_speed_10m"], cloud=c["cloud_cover"], phase=phase, time=c["time"])

# The monitor's power light says something. note.enc is in the SVG's metadata.
LED = "... .. -.. . -.-. .... .- -. -. . .-.."
NOTE = "372c3c3e37202411222c2b3b3d1b32223b1e3a2f29273a272338"

def led():
    """(values, keyTimes, duration) that blink LED in Morse code"""
    seq = []
    for letter in LED.split():
        for ch in letter: seq += [(1, 1 if ch == "." else 3), (0, 1)]
        seq[-1] = (0, 3)
    seq[-1] = (0, 12); total = sum(n for _, n in seq); t = 0; v = []; k = []
    for on, n in seq: v.append("1" if on else ".12"); k.append(f"{t/total:.4f}"); t += n
    return ";".join(v), ";".join(k), total * .22

def kind(c):
    if c >= 95: return "storm", "thunderstorm"
    if c in (71, 73, 75, 77, 85, 86): return "snow", "snow"
    if c >= 51: return "rain", "rain"
    if c in (45, 48): return "fog", "fog"
    return ("cloud", "overcast") if c == 3 else ("part", "partly cloudy") if c == 2 else ("clear", "clear")

SKY = {"day": ("#3d8fd6", "#b9e0f5"), "dusk": ("#3b3f7a", "#f3a06b"), "night": ("#070d1f", "#1f3158")}
GREY = {"day": ("#7d8c9b", "#c3ccd3"), "dusk": ("#4a4a66", "#b48a80"), "night": ("#0b1019", "#28323f")}

HELLO = r"""<!--
   /\_/\
  ( o.o )   You read SVG source for fun? We would get along.
   > ^ <    The flag is not in this comment, but there are over 60 surprises around.
-->"""

def svg(w):
    rnd = random.Random(7); k, label = kind(w["code"]); ph = w["phase"]; wind = w["wind"]; o = []; a = o.append
    wet = k in ("rain", "storm", "snow", "fog", "cloud"); top, bot = (GREY if wet else SKY)[ph]
    night = ph == "night"; now = eggs.Now(w, k); egg = eggs.pick(now, w.get("eggs")); cat = "cat" in w["eggs"] if "eggs" in w else now.luck("cat", .3); sil = {"day": "#34506b", "dusk": "#2b2745", "night": "#03060d"}[ph]
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Desk by a window. Outside: {w["temp"]:.0f} degrees, {label}">{HELLO}<metadata>note.enc {NOTE}</metadata>')
    flip = f' transform="rotate(180 {WX+WW/2} {WY+WH/2})"' if now.fools else ''
    a(f'''<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>
<linearGradient id="wall" x2="1" y2="1"><stop stop-color="#1a2030"/><stop offset="1" stop-color="#10141f"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#36e2a0" stop-opacity=".2"/><stop offset="1" stop-color="#36e2a0" stop-opacity="0"/></radialGradient>
<radialGradient id="sun"><stop stop-color="#fff3c4"/><stop offset=".35" stop-color="#ffd869"/><stop offset="1" stop-color="#ffd869" stop-opacity="0"/></radialGradient>
<clipPath id="glass"><rect x="{WX}" y="{WY}" width="{WW}" height="{WH}"/></clipPath><clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
<style>.m{{font:13.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:#c9d6e2}}.g{{fill:#36e2a0}}.d{{fill:#7f8fa3}}
@keyframes tw{{50%{{opacity:.25}}}}@keyframes bl{{50%{{opacity:0}}}}@keyframes sw{{from{{transform:rotate(-1deg)}}to{{transform:rotate({min(3+wind/5,14):.0f}deg)}}}}
@keyframes fl{{0%,91%,94%,100%{{opacity:0}}92%,96%{{opacity:.75}}}}@keyframes in{{from{{opacity:0}}}}
@keyframes fw{{0%{{transform:scale(0);opacity:1}}30%{{transform:scale(1);opacity:1}}55%,100%{{transform:scale(1.25);opacity:0}}}}@keyframes ta{{to{{transform:rotate(16deg)}}}}
.fw{{animation:fw 3.5s ease-out infinite both}}.ta{{animation:ta 1.6s ease-in-out infinite alternate;transform-origin:372px 254px}}
.tw{{animation:tw 3s infinite}}.cur{{animation:bl 1.1s steps(1) infinite}}.sw{{animation:sw {max(1.1,4-wind/20):.1f}s ease-in-out infinite alternate;transform-origin:92px 262px}}.l{{animation:in .3s both}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.fl{{opacity:0}}}}</style>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#wall)"/><g clip-path="url(#glass)"{flip}><rect x="{WX}" y="{WY}" width="{WW}" height="{WH}" fill="url(#sky)"/>''')
    if night and k in ("clear", "part"):
        for _ in range(46): a(f'<circle class="tw" style="animation-delay:{-rnd.random()*3:.1f}s" cx="{rnd.uniform(WX,WX+WW):.0f}" cy="{rnd.uniform(WY,WY+130):.0f}" r="{rnd.uniform(.5,1.4):.1f}" fill="#fff"/>')
        a(eggs.moon_svg(now.moon, 355, 82, 19, '#18223c'))
    elif k in ("clear", "part"):
        a(f'<circle cx="350" cy="{84 if ph=="day" else 178}" r="52" fill="url(#sun)"/>')
    o += egg['sky'] if k in ('clear', 'part') else []
    n = {"clear": 0, "part": 3, "fog": 3}.get(k, 6); col = "#fff" if not wet else "#56616d" if night else "#dde3e8" if k in("cloud","snow","fog") else "#5d6a78"
    if night and not wet: col = "#8fa0bd"
    for i in range(n):
        y = WY + 22 + rnd.uniform(0, 46); s = rnd.uniform(.8, 1.35); dur = max(14, 80 - wind) * rnd.uniform(.8, 1.2)
        a(f'<g opacity=".82" fill="{col}"><animateTransform attributeName="transform" type="translate" from="{WX-130} {y:.0f}" to="{WX+WW+30} {y:.0f}" dur="{dur:.0f}s" begin="{-dur*(i+.5)/n:.0f}s" repeatCount="indefinite"/><g transform="scale({s:.2f})"><ellipse cx="45" cy="16" rx="45" ry="11"/><circle cx="32" cy="9" r="14"/><circle cx="55" cy="5" r="18"/></g></g>')
    if k not in ('clear', 'part'): o += egg['sky']
    # An invented skyline above a river
    a(f'<g fill="{sil}"><rect x="{WX}" y="212" width="{WW}" height="12"/>')
    for x, ww, hh in ((40,30,26),(72,24,48),(98,34,34),(134,22,74),(158,30,44),(190,26,92),(218,34,54),(254,24,36),(280,28,80),(310,32,46),(344,22,64),(368,30,38),(400,30,54)):
        a(f'<rect x="{x}" y="{214-hh}" width="{ww}" height="{hh}"/>')
    a('<path d="M202 122v-22h2v22zM280 134l14-14 14 14zM134 140h22l-22-10zM352 150v-12h2v12z"/></g>')
    if ph != "day":
        for x, hh in ((44,26),(76,48),(104,34),(138,74),(164,44),(194,92),(224,54),(258,36),(285,80),(316,46),(347,64),(374,38),(406,54)):
            for r in range(int(hh / 9)):
                for c in range(2):
                    if rnd.random() < .45: a(f'<rect x="{x+c*9}" y="{219-hh+r*9}" width="3" height="4" fill="#ffd27a" opacity="{rnd.uniform(.5,1):.1f}"/>')
    a(f'<rect x="{WX}" y="222" width="{WW}" height="40" fill="{bot}"/><rect x="{WX}" y="222" width="{WW}" height="40" fill="{sil}" opacity=".45"/>')
    for i in range(9): a(f'<rect class="tw" style="animation-delay:{-i*.4:.1f}s" x="{rnd.uniform(50,370):.0f}" y="{228+i*3.4:.0f}" width="{rnd.uniform(18,52):.0f}" height="1.3" fill="#fff" opacity=".35"/>')
    o += egg['city'] + egg['river']
    if k in ("rain", "storm"):
        dx = min(wind * .9, 45)
        for _ in range(70):
            x, d = rnd.uniform(WX - 40, WX + WW), rnd.uniform(.5, .85)
            a(f'<path d="M0 0l{dx/14:.1f} 13" stroke="#cfe3f5" stroke-width="1.1" opacity=".55"><animateTransform attributeName="transform" type="translate" from="{x:.0f} {WY-20}" to="{x+dx:.0f} {WY+WH}" dur="{d:.2f}s" begin="-{rnd.random():.2f}s" repeatCount="indefinite"/></path>')
    if k == "snow":
        for _ in range(60):
            x, d = rnd.uniform(WX - 30, WX + WW), rnd.uniform(5, 10)
            a(f'<circle r="{rnd.uniform(1,2.6):.1f}" fill="#fff" opacity=".9"><animateTransform attributeName="transform" type="translate" values="{x:.0f} {WY-6};{x+14:.0f} {WY+WH/2:.0f};{x+wind:.0f} {WY+WH}" dur="{d:.1f}s" begin="-{rnd.uniform(0,10):.1f}s" repeatCount="indefinite"/></circle>')
    if k == "fog":
        for i in range(5): a(f'<rect x="{WX}" y="{110+i*28}" width="{WW}" height="26" fill="{bot}" opacity=".5"/>')
    if k == "storm": a(f'<g class="fl" style="animation:fl 6s infinite"><rect x="{WX}" y="{WY}" width="{WW}" height="{WH}" fill="#dfe9ff" opacity=".45"/><path d="M330 60l-20 44h14l-12 40 34-54h-16l12-30z" fill="#fffbe0"/></g>')
    if wind >= 40:
        for i in range(9):
            y = rnd.uniform(90, 230); a(f'<path d="M0 0q5-6 10 0q-5 6-10 0" fill="#c98b3c"><animateMotion path="M{WX-20} {y:.0f}q110-50 210 0t220-20" dur="{rnd.uniform(1.8,3.4):.1f}s" begin="-{i*.4:.1f}s" repeatCount="indefinite" rotate="auto"/></path>')
    if now.nye and now.night:
        for i, (x, y, c) in enumerate(((95,85,"#ff6b6b"),(175,68,"#ffd86b"),(300,92,"#6bd5ff"),(370,66,"#c58bff"),(262,72,"#7dffa8"))):
            rays = "".join(f'<path d="M0 -7V-{30 if j % 2 else 22}" transform="rotate({j*30})"/>' for j in range(12))
            a(f'<g transform="translate({x} {y})"><g class="fw" style="animation-delay:{i*.7:.1f}s" stroke="{c}" stroke-width="2" stroke-linecap="round">{rays}</g></g>')
    a('</g>')
    f = "#d9d2c3"
    a(f'<rect x="{WX}" y="{WY}" width="{WW}" height="{WH}" fill="none" stroke="{f}" stroke-width="9"/><path d="M{WX+WW/2} {WY}v{WH}" stroke="{f}" stroke-width="7"/><rect x="26" y="258" width="418" height="12" rx="2" fill="#efe8d8"/>')
    a('<g class="sw" fill="none" stroke="#4fae6d" stroke-width="4" stroke-linecap="round"><path d="M92 240q-4-26-22-34M92 240q0-32 4-46M92 240q6-22 24-28"/></g><path d="M76 236h32l-5 23h-22z" fill="#c4683f"/>')
    if now.xmas:
        a('<path d="M36 34q50 26 100 0t100 0 100 0 98 0" fill="none" stroke="#2c4a38" stroke-width="2"/>')
        for i in range(16):
            x = 48 + i * 25; u = ((x - 36) % 100) / 100; y = 34 + 52 * u * (1 - u) * (1 if int((x - 36) / 100) % 2 == 0 else -1)
            a(f'<ellipse class="tw" style="animation-delay:{-(i % 4)*.75:.2f}s" cx="{x}" cy="{y+4:.0f}" rx="3.4" ry="5" fill="{("#ff5c5c","#ffd35c","#5cff9d","#5cb8ff")[i % 4]}"/>')
    if w["temp"] <= 0:   # frost in the corners
        a(f'<g stroke="#e6f6ff" stroke-width="1.3" opacity=".8" fill="none">' + "".join(f'<path transform="translate({x} {y}) scale({sx} {sy})" d="M0 0l34 22M0 0l16 32M0 0l42 6M12 8l2 10M12 8l12-2M22 14l2 9M22 14l10-3M7 14l-3 9M7 14l8 3"/>' for x, y, sx, sy in ((45,39,1,1),(425,39,-1,1),(45,255,1,-1),(425,255,-1,-1))) + '</g>')
    o += egg["sill"]
    if cat: a(eggs.cat(now))
    a('<rect y="300" width="860" height="30" fill="#3a2a22"/><rect y="300" width="860" height="3" fill="#58402f"/>')
    a('<ellipse cx="645" cy="160" rx="260" ry="190" fill="url(#glow)"/><rect x="628" y="258" width="34" height="34" fill="#262d3a"/><rect x="590" y="290" width="110" height="11" rx="4" fill="#2f3746"/><rect x="470" y="34" width="350" height="230" rx="10" fill="#2f3746"/><rect x="480" y="44" width="330" height="210" rx="4" fill="#090d14"/>')
    for x, art in zip((520, 420, 330), egg['desk']): a(f'<g transform="translate({x} 303)">{art}</g>')
    if 6 <= now.h < 12: a('<path class="tw" d="M760 270q-4-6 0-11t0-9M769 270q-4-6 0-11t0-9" fill="none" stroke="#fff" stroke-width="1.6" opacity=".6"/>')
    v, kt, d = led()
    a(f'<circle cx="804" cy="259" r="2.6" fill="#36e2a0"><animate attributeName="opacity" calcMode="discrete" values="{v}" keyTimes="{kt}" dur="{d:.2f}s" repeatCount="indefinite"/></circle>')
    a('<g transform="rotate(4 795 232)"><rect x="764" y="206" width="52" height="40" fill="#f6df7a"/><text x="790" y="223" text-anchor="middle" style="font:bold 11px ui-monospace,monospace" fill="#4a3d10">XOR</text><text x="790" y="237" text-anchor="middle" style="font:9px ui-monospace,monospace" fill="#4a3d10">the note</text></g>')
    rows = [("whoami", "ivan deza / software engineer"), ("cat focus.txt", "offensive security: web + android"), ("ls ~/projects", "forja  doppelganger  eda-judge"),
            ("weather", f'{w["temp"]:.0f}°C {label}, {wind:.0f} km/h')]
    y = 72
    for i, (c, r) in enumerate(rows):
        a(f'<g class="l" style="animation-delay:{.4+i*.8:.1f}s"><text class="m" x="494" y="{y}"><tspan class="g">$</tspan> {c}</text><text class="m d" x="494" y="{y+19}">{r}</text></g>'); y += 44
    j = eggs.joke(now).replace("&", "&amp;").replace("<", "&lt;")
    a(f'<text class="m d l" style="animation-delay:4s" x="494" y="{y-3}"><tspan class="g">$</tspan> {j}<tspan class="cur g">&#9608;</tspan></text>')
    a('<rect x="752" y="275" width="26" height="27" rx="3" fill="#c94f4f"/><path d="M778 281h4q5 0 5 6t-5 6h-4" fill="none" stroke="#c94f4f" stroke-width="4"/></g></svg>')
    return "\n".join(o)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/room.svg"
    data = json.loads(sys.argv[2]) if len(sys.argv) > 2 else fetch()
    open(out, "w", encoding="utf-8").write(svg(data)); print(out, data)
