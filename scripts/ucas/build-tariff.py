# /// script
# dependencies = ["openpyxl"]
# ///
"""Build data/ucas_tariff.json, the numbers behind /ucas-points-calculator/.

    uv run scripts/ucas/build-tariff.py

Every figure comes from UCAS. Most are read straight out of UCAS's own 2027
Tariff tables (sources/ucas-tariff-tables-2027.xlsx, downloaded on 1 Dec 2026
from ucas.com/advisers/.../information-new-ucas-tariff-advisers, the "2027
Tariff tables" link). A Level, AS and the Extended Project are not rows in
that spreadsheet, so their points are written out below from UCAS's "UCAS
Tariff tables" PDF (pages 10, 11 and 22), and the A Level row is cross-checked
against the worked example in UCAS's Tariff guide (October 2025, page 6).

The script stops with an error if anything it reads disagrees with what is
written here, so a new year's spreadsheet can't change a number quietly.
When UCAS publishes the 2028 tables: download them, point XLSX at the new
file, run this, and read every error before changing EXPECT.
"""
import json, re, sys, pathlib, collections
import openpyxl

ROOT = pathlib.Path(__file__).resolve().parents[2]
XLSX = ROOT / "scripts/ucas/sources/ucas-tariff-tables-2027.xlsx"
OUT = ROOT / "data/ucas_tariff.json"

wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
main = [r for r in wb["TARIFF POINTS"].iter_rows(min_row=2, values_only=True) if r[1]]

def from_main(pattern):
    """grade -> points for every row whose title matches; all matching
    qualifications must agree, or we stop."""
    seen = collections.defaultdict(set)
    for r in main:
        if re.search(pattern, str(r[1])):
            seen[str(r[4]).strip()].add(r[6])
    if not seen:
        sys.exit(f"no rows for {pattern!r}")
    bad = {g: p for g, p in seen.items() if len(p) != 1}
    if bad:
        sys.exit(f"rows disagree for {pattern!r}: {bad}")
    return {g: p.pop() for g, p in seen.items()}

def from_sheet(sheet, tcol, pattern, gcol, pcol):
    seen = collections.defaultdict(set)
    for r in wb[sheet].iter_rows(min_row=2, values_only=True):
        if r[tcol] and re.search(pattern, str(r[tcol]).strip()):
            seen[str(r[gcol]).strip()].add(r[pcol])
    if not seen:
        sys.exit(f"no rows in {sheet} for {pattern!r}")
    return {g: p.pop() for g, p in seen.items() if len(p) == 1}

def pick(found, grades):
    """keep these grades, in this order, and make sure each exists"""
    missing = [g for g in grades if g not in found]
    if missing:
        sys.exit(f"missing grades {missing} in {found}")
    return [[g, found[g]] for g in grades]

def check(name, got, expect):
    if [list(x) for x in got] != [list(x) for x in expect]:
        sys.exit(f"{name}: spreadsheet {got} != expected {expect}")
    return got

# ---- what UCAS publishes, written out so any change is caught ------------
EXPECT = {
    "alevel":   [["A*", 56], ["A", 48], ["B", 40], ["C", 32], ["D", 24], ["E", 16]],
    "as":       [["A", 20], ["B", 16], ["C", 12], ["D", 10], ["E", 6]],
    "epq":      [["A*", 28], ["A", 24], ["B", 20], ["C", 16], ["D", 12], ["E", 8]],
    "coremaths":[["A", 20], ["B", 16], ["C", 12], ["D", 10], ["E", 6]],
    "btec_ed":  [["D*D*D*", 168], ["D*D*D", 160], ["D*DD", 152], ["DDD", 144], ["DDM", 128], ["DMM", 112], ["MMM", 96], ["MMP", 80], ["MPP", 64], ["PPP", 48]],
    "btec_dip": [["D*D*", 112], ["D*D", 104], ["DD", 96], ["DM", 80], ["MM", 64], ["MP", 48], ["PP", 32]],
    "btec_fd":  [["D*", 84], ["D", 72], ["M", 48], ["P", 24]],
    "btec_ec":  [["D*", 56], ["D", 48], ["M", 32], ["P", 16]],
    "btec_c":   [["D*", 28], ["D", 24], ["M", 16], ["P", 8]],
    "tlevel":   [["D*", 168], ["D", 144], ["M", 120], ["P (A*-C)", 96], ["P (D-E)", 72]],
    "ib_hl":    [["7", 56], ["6", 48], ["5", 40], ["4", 32], ["3", 24], ["2", 16], ["1", 12]],
    "ib_sl":    [["7", 28], ["6", 24], ["5", 20], ["4", 16], ["3", 12], ["2", 8], ["1", 6]],
    "ib_tok":   [["A", 12], ["B", 10], ["C", 8], ["D", 6], ["E", 4]],
    "ib_ee":    [["A", 12], ["B", 10], ["C", 8], ["D", 6], ["E", 4]],
    "higher":   [["A", 33], ["B", 27], ["C", 21], ["D", 15]],
    "adv_higher":[["A", 56], ["B", 48], ["C", 40], ["D", 32]],
    "wbq":      [["A*", 56], ["A", 48], ["B", 40], ["C", 32], ["D", 24], ["E", 16]],
    "ilc_h":    [["H1", 36], ["H2", 30], ["H3", 24], ["H4", 18], ["H5", 12], ["H6", 9]],
    "ilc_o":    [["O1", 12], ["O2", 10], ["O3", 8], ["O4", 6]],
    "music8":   [["Distinction", 30], ["Merit", 27], ["Pass", 24]],
    "music7":   [["Distinction", 16], ["Merit", 14], ["Pass", 12]],
    "music6":   [["Distinction", 12], ["Merit", 10], ["Pass", 8]],
    "theory8":  [["Distinction", 10], ["Merit", 9], ["Pass", 8]],
    "theory7":  [["Distinction", 8], ["Merit", 7], ["Pass", 6]],
    "theory6":  [["Distinction", 6], ["Merit", 5], ["Pass", 4]],
}

DMP = {"Distinction": "D", "Merit": "M", "Pass": "P"}
def music(pattern, key):
    f = from_main(pattern)
    return check(key, [[w, f[c]] for w, c in DMP.items()], EXPECT[key])

q = {}
# The spreadsheet lists these as generic rows with no QAN (" A Level", " AS",
# " Extended Project"). They must also match UCAS's Tariff tables PDF (pages
# 10, 11 and 22), written out in EXPECT.
q["alevel"] = check("alevel", pick(from_main(r"^\s*A Level\s*$"), ["A*", "A", "B", "C", "D", "E"]), EXPECT["alevel"])
q["as"] = check("as", pick(from_main(r"^\s*AS\s*$"), ["A", "B", "C", "D", "E"]), EXPECT["as"])
q["epq"] = check("epq", pick(from_main(r"^\s*Extended Project\s*$"), ["A*", "A", "B", "C", "D", "E"]), EXPECT["epq"])
# The named A Level the spreadsheet lists (AQA Biblical Hebrew) must match too.
check("alevel (AQA GCE row)", pick(from_main(r"AQA Advanced\s+Level 3 GCE"), ["A*", "A", "B", "C", "D", "E"]), EXPECT["alevel"])

q["coremaths"] = check("coremaths", pick(from_main(r"\(Core Maths\)"), ["A", "B", "C", "D", "E"]), EXPECT["coremaths"])

# BTEC Nationals by size. The Extended Diploma grades are split across two
# rows per qualification in the spreadsheet, so merge them.
ed = {}
ed.update(from_main(r"^Pearson BTEC Level 3 National Extended Diploma in"))
q["btec_ed"] = check("btec_ed", pick(ed, [g for g, _ in EXPECT["btec_ed"]]), EXPECT["btec_ed"])
dip = from_main(r"^Pearson BTEC Level 3 National Certificate in Children")  # 720 GLH, size band 8
q["btec_dip"] = check("btec_dip", pick(dip, [g for g, _ in EXPECT["btec_dip"]]), EXPECT["btec_dip"])
q["btec_fd"] = check("btec_fd", pick(from_main(r"^Pearson BTEC Level 3 National Foundation Diploma in"), ["D*", "D", "M", "P"]), EXPECT["btec_fd"])
# 360 GLH (size band 4) and 180 GLH (size band 2) graded P/M/D/D*
def by_size(glh, band):
    seen = collections.defaultdict(set)
    for r in main:
        if "BTEC" in str(r[1]) and "National" in str(r[1]) and r[2] == glh and r[3] == band:
            seen[str(r[4])].add(r[6])
    return {g: p.pop() for g, p in seen.items() if len(p) == 1}
q["btec_ec"] = check("btec_ec", pick(by_size(360, 4), ["D*", "D", "M", "P"]), EXPECT["btec_ec"])
q["btec_c"] = check("btec_c", pick(by_size(180, 2), ["D*", "D", "M", "P"]), EXPECT["btec_c"])

tl = from_sheet("T LEVELS", 1, r"FULL T LEVEL ACHIEVED", 4, 5)
check("tlevel", pick(tl, [g for g, _ in EXPECT["tlevel"]]), EXPECT["tlevel"])
# Shown with the words the guide uses (page 11): the letter is the core grade.
TL_LABEL = {"D*": "Distinction*", "D": "Distinction", "M": "Merit",
            "P (A*-C)": "Pass, A* to C in the core", "P (D-E)": "Pass, D or E in the core"}
q["tlevel"] = [[TL_LABEL[g], p] for g, p in EXPECT["tlevel"]]

hl = from_main(r"^IBO Certificate in Higher Level$")
q["ib_hl"] = check("ib_hl", [[g, hl["H" + g]] for g, _ in EXPECT["ib_hl"]], EXPECT["ib_hl"])
sl = from_main(r"^IBO Certificate in Standard Level$")
q["ib_sl"] = check("ib_sl", [[g, sl["S" + g]] for g, _ in EXPECT["ib_sl"]], EXPECT["ib_sl"])
q["ib_tok"] = check("ib_tok", pick(from_main(r"IBO Certificate in Theory of Knowledge \(603"), list("ABCDE")), EXPECT["ib_tok"])
q["ib_ee"] = check("ib_ee", pick(from_main(r"IBO Certificate in Extended Essay"), list("ABCDE")), EXPECT["ib_ee"])

q["higher"] = check("higher", pick(from_sheet("TARIFF SCOTLAND", 1, r"^Scottish Higher$", 4, 6), list("ABCD")), EXPECT["higher"])
q["adv_higher"] = check("adv_higher", pick(from_sheet("TARIFF SCOTLAND", 1, r"^Scottish Advanced Higher$", 4, 6), list("ABCD")), EXPECT["adv_higher"])
q["wbq"] = check("wbq", pick(from_main(r"WJEC Level 3 Advanced Skills Baccalaureate Wales"), ["A*", "A", "B", "C", "D", "E"]), EXPECT["wbq"])
q["ilc_h"] = check("ilc_h", pick(from_sheet("IRISH LEAVING CERTIFICATE", 0, r"Higher Level", 4, 6), ["H1", "H2", "H3", "H4", "H5", "H6"]), EXPECT["ilc_h"])
q["ilc_o"] = check("ilc_o", pick(from_sheet("IRISH LEAVING CERTIFICATE", 0, r"Ordinary Level", 4, 6), ["O1", "O2", "O3", "O4"]), EXPECT["ilc_o"])

for n in (8, 7, 6):
    q[f"music{n}"] = music(rf"ABRSM Level 3 Certificate in Graded Examination in Music Performance.*\(Grade {n}\)", f"music{n}")
    q[f"theory{n}"] = music(rf"ABRSM Level 3 Certificate in Graded Examination in Music Theory \(Grade {n}\)", f"theory{n}")

access = []
for r in wb["ACCESS TO HE"].iter_rows(min_row=2, values_only=True):
    if r[0]:
        d, m, p, pts = int(r[2]), int(r[3]), int(r[4]), int(r[5])
        if d + m + p != 45:
            sys.exit(f"Access row doesn't add to 45: {r}")
        access.append([d, m, p, pts])
if [45, 0, 0, 144] not in access or [0, 0, 45, 48] not in access:
    sys.exit("Access to HE end points moved")

# ---- labels, groups and order for the calculator -------------------------
META = [
    ("A-Levels and more", [
        ("alevel", "A-Level", ""),
        ("as", "AS-Level", "A standalone AS, not one that went on to a full A-Level"),
        ("epq", "Extended Project (EPQ)", ""),
        ("coremaths", "Core Maths", "Level 3 Core Maths, from any exam board"),
    ]),
    ("BTEC and T Levels", [
        ("btec_ed", "BTEC National Extended Diploma", "3 A-Levels in size (1,080 hours). BTECs from 2010 on"),
        ("btec_dip", "BTEC National Diploma", "2 A-Levels in size (720 hours). BTECs from 2010 on"),
        ("btec_fd", "BTEC National Foundation Diploma", "1.5 A-Levels in size (510 to 540 hours). BTECs from 2010 on"),
        ("btec_ec", "BTEC National Extended Certificate", "1 A-Level in size (360 hours). BTECs from 2010 on"),
        ("btec_c", "BTEC National Certificate", "Half an A-Level in size (180 hours). BTECs from 2010 on"),
        ("tlevel", "T Level", "Overall grade for a full T Level"),
    ]),
    ("International Baccalaureate", [
        ("ib_hl", "IB Higher Level subject", ""),
        ("ib_sl", "IB Standard Level subject", ""),
        ("ib_tok", "IB Theory of Knowledge", ""),
        ("ib_ee", "IB Extended Essay", ""),
    ]),
    ("Scotland, Wales and Ireland", [
        ("higher", "Scottish Higher", ""),
        ("adv_higher", "Scottish Advanced Higher", ""),
        ("wbq", "Advanced Skills Baccalaureate Wales", "Or the Advanced Skills Challenge Certificate"),
        ("ilc_h", "Irish Leaving Certificate, Higher Level", ""),
        ("ilc_o", "Irish Leaving Certificate, Ordinary Level", ""),
    ]),
    ("Music, speech and drama", [
        ("music8", "Grade 8 music practical, speech or drama", "ABRSM, Trinity, LAMDA, LCM or ESB. A few other boards differ"),
        ("music7", "Grade 7 music practical, speech or drama", "ABRSM, Trinity, LAMDA, LCM or ESB. A few other boards differ"),
        ("music6", "Grade 6 music practical, speech or drama", "ABRSM, Trinity, LAMDA, LCM or ESB. A few other boards differ"),
        ("theory8", "Grade 8 music theory", "ABRSM, Trinity, LCM or RSL"),
        ("theory7", "Grade 7 music theory", "ABRSM, Trinity, LCM or RSL"),
        ("theory6", "Grade 6 music theory", "ABRSM, Trinity, LCM or RSL"),
    ]),
]
groups = []
for gname, items in META:
    groups.append({"name": gname, "quals": [
        {"id": k, "name": n, "note": note, "grades": q.pop(k)} for k, n, note in items]})
if q:
    sys.exit(f"built but not placed: {sorted(q)}")

OUT.write_text(json.dumps({
    "entry": "2027",
    "checked": "2026-12-01",
    "source": "UCAS Tariff tables for 2027 entry, and UCAS's Tariff guide",
    "groups": groups,
    "access": access,
}, indent=1, ensure_ascii=False) + "\n")
print(f"wrote {OUT.relative_to(ROOT)}: {sum(len(g['quals']) for g in groups)} qualifications, {len(access)} Access to HE profiles")
