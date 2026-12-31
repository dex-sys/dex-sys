#!/usr/bin/env python3
"""Checks a CTF submission and adds the solver to README.md. Prints: new, already or wrong."""
import datetime, hashlib, hmac, os, re
flag, login, body = os.environ["CTF_FLAG"], os.environ["LOGIN"], os.environ.get("BODY") or ""
assert flag and re.fullmatch(r"[A-Za-z0-9-]{1,39}", login)
want = hashlib.sha256(f"{flag}:{login.lower()}".encode()).hexdigest()
if not any(hmac.compare_digest(want, p.lower()) for p in re.findall(r"\b[0-9a-fA-F]{64}\b", body)[:20]):
    print("wrong"); raise SystemExit
START, END = "<!-- fame:start -->\n", "<!-- fame:end -->"
text = open("README.md", encoding="utf-8").read()
head, rest = text.split(START); mid, tail = rest.split(END)
rows = [l for l in mid.splitlines() if re.match(r"\d+\. ", l)]
if any(f"[{login.lower()}]" in l.lower() for l in rows):
    print("already"); raise SystemExit
first = " · first blood" if not rows else ""
rows.append(f"{len(rows)+1}. [{login}](https://github.com/{login}) · {datetime.date.today():%Y-%m-%d}{first}")
open("README.md", "w", encoding="utf-8").write(head + START + "\n".join(rows) + "\n" + END + tail)
print("new")
