#!/usr/bin/env python3
"""Check the subject guides in data/subject_guides/ before they go on the subject pages.

    python3 scripts/check-subject-guides.py                     (every guide)
    python3 scripts/check-subject-guides.py a-level-biology     (one guide)

Each guide is shown on its /study/subjects/ page (layouts/partials/subject-guide.html):
the boards, the first 6 "where marks are lost" points, the first 6 topics, the pathway
and up to 6 FAQs (subject-guide-picks.html leaves out any FAQ whose "avoid" phrases are
already in the page's own FAQs). Items should still stand on their own, so the order can
change: no "that same paper", no "as above".

FAIL: a missing field, a pool smaller than the page shows, an item outside its word
range, a duplicate id, an item that leans on another one, or a voice rule from
scripts/check-pages.py (banned words and phrases, em or en dashes, exclamation marks,
grade promises, employer wording) plus the house spellings (A-Level, one-to-one).
Exit code 1 if any guide fails.
"""
import importlib.util
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
GUIDES = ROOT / "data" / "subject_guides"

spec = importlib.util.spec_from_file_location("check_pages", ROOT / "scripts" / "check-pages.py")
cp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cp)

# How many a subject page shows (subject-guide-picks.html) and the smallest pool allowed.
POOLS = {"marks": (6, 6), "topics": (6, 6), "faqs": (6, 6)}
WORDS = {"marks": (25, 70), "topics": (6, 26), "faqs": (45, 95)}
LEANS = re.compile(r"\b(that same|the same paper|as above|see above|mentioned above|the previous|the last point|as we said)\b", re.I)
EMPLOYER = re.compile(r"\b(our employed|we employ|our staff tutors?|our (?:[\w-]+ ){0,3}tutor team|in-house tutors?|join our team)\b", re.I)
SPELLING = [
    (re.compile(r"\bA[ -]level\b"), 'write "A-Level"'),
    (re.compile(r"\b(1-to-1|one to one)\b", re.I), 'write "one-to-one"'),
    (re.compile(r"\b(color|favorite|behavior|organiz|analyz|center)\w*\b", re.I), "use British spelling"),
]
# "Program" is British for computer code, so only the other subjects must write "programme".
# "Programming" and "programmer" are right everywhere.
PROGRAM = re.compile(r"\bprograms?\b", re.I)


def words(s):
    return len(re.findall(r"[A-Za-z0-9£%*'’-]+", s))


def voice(text, key=""):
    out = []
    low = text.lower()
    for w in cp.BANNED_WORDS:
        if re.search(r"\b" + re.escape(w) + r"\b", low):
            out.append(f'banned word "{w}"')
    for p in cp.BANNED_PHRASES:
        if p in low:
            out.append(f'banned phrase "{p}"')
    for p in cp.PROMISES:
        for m in re.finditer(re.escape(p), low):
            if not cp.NEGATION.search(low[max(0, m.start() - 40):m.start()]):
                out.append(f'grade promise "{p}"')
    if "—" in text or "–" in text:
        out.append("em or en dash")
    if "!" in text:
        out.append("exclamation mark")
    if " & " in text:
        out.append('"&" in body copy (write "and")')
    if EMPLOYER.search(text):
        out.append("employer wording (we match families with tutors on our platform)")
    for rx, why in SPELLING:
        m = rx.search(text)
        if m:
            out.append(f'"{m.group(0)}": {why}')
    if "computer-science" not in key and PROGRAM.search(text):
        out.append(f'"{PROGRAM.search(text).group(0)}": write "programme" (British), unless it means computer code')
    return out


def check(path):
    g = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    key = path.stem
    subject = key.split("-", 2)[-1].replace("-", " ") if key.startswith("a-level-") else key.split("-", 1)[-1].replace("-", " ")
    fails = []
    for f in ["boards_heading", "boards_lead", "boards", "marks_heading", "marks", "topics_heading", "topics", "path_heading", "path", "faqs"]:
        if not g.get(f):
            fails.append(f"missing {f}")
    for f in ["boards_heading", "marks_heading", "topics_heading", "path_heading"]:
        if g.get(f) and subject.lower() not in g[f].lower():
            fails.append(f'{f} should name the subject ("{subject}")')
    for b in g.get("boards") or []:
        if not b.get("name") or not b.get("papers"):
            fails.append(f"board without a name or papers: {b}")
    for pool, (shown, least) in POOLS.items():
        items = g.get(pool) or []
        if len(items) < least:
            fails.append(f"{pool}: {len(items)} items, need at least {least} ({shown} shown on the page)")
        ids = [i.get("id") for i in items]
        if len(set(ids)) != len(ids) or None in ids:
            fails.append(f"{pool}: every item needs its own id")
        lo, hi = WORDS[pool]
        for i in items:
            text = i.get("a") if pool == "faqs" else i.get("body")
            if not text or (pool == "faqs" and not i.get("q")) or (pool != "faqs" and not i.get("title")):
                fails.append(f"{pool}/{i.get('id')}: missing text")
                continue
            n = words(text)
            if not lo <= n <= hi:
                fails.append(f"{pool}/{i.get('id')}: {n} words (keep to {lo} to {hi})")
            if LEANS.search(text):
                fails.append(f'{pool}/{i.get("id")}: leans on another item ("{LEANS.search(text).group(0)}"); each one must stand alone')
    texts = []
    def walk(v):
        if isinstance(v, str):
            texts.append(v)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, dict):
            for k, x in v.items():
                if k not in ("id", "spec"):
                    walk(x)
    walk(g)
    for t in texts:
        for f in voice(t, key):
            fails.append(f"{f}: {t[:90]}")
    total = sum(words(t) for t in texts)
    return fails, total


def main():
    names = sys.argv[1:]
    paths = [GUIDES / f"{n}.yaml" for n in names] if names else sorted(GUIDES.glob("*.yaml"))
    bad = 0
    for p in paths:
        fails, total = check(p)
        print(f"{'FAIL' if fails else 'OK  '}  {p.stem}  ({total} words in the guide)")
        for f in fails:
            print(f"      - {f}")
        bad += bool(fails)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
