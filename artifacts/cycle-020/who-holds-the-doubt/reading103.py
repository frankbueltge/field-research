"""Reading 103 (session 302): what the log rewrote. Every 2026 notification of the NRC's daily Event Notification
Reports read at every posting, and the 22 Part 21 events of reading 102 read again at every posting (CODEBOOK103.md).

Usage:
  python3 reading103.py fetch <cache directory>
      Fetches the NRC's 2026 index and every daily report it lists, directly, one request at a time, into the cache
      (outside this repository). Writes pages103.json beside this script (days, addresses, hashes; no texts).
  python3 reading103.py read <cache directory> <reactor list html>
      Reads every event block of every page, compares each pair of consecutive postings of an event, codes what changed
      by rule (the script's reading), reads the 22 Part 21 events for plants at every posting (reading 102's mech_one),
      compares with the Atelier's after.json, joins the conductor's codes (codes103.json) where they exist, and writes
      results103.json and data103.js. Without codes103.json it writes pairs103-for-conductor.json into the cache for
      the conductor's reading (not committed).
Python 3, standard library only.
"""
import datetime as dt
import difflib
import hashlib
import html
import json
import os
import random
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reading102 import mech_one, sites, kappa  # noqa: E402

YEAR = ("https://www.nrc.gov/documents-reports/document-collections/events-reports-associated-with/"
        "event-notification-reports/2026")
UA = {"User-Agent": "Mozilla/5.0 (compatible; field research build)"}
ATELIER = ("https://raw.githubusercontent.com/frankbueltge/ulysses/%s/artifacts/cycle-020/cannot-be-ruled-out/data/"
           "after.json")
ATELIER_COMMIT = "main"
TODAY = "2026-12-03"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def get(url, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except Exception as e:  # recorded and retried, never guessed past
            print("  retry", url, e, file=sys.stderr)
            time.sleep(4 * (k + 1))
    raise SystemExit("could not fetch " + url)


def fetch(cache):
    os.makedirs(cache, exist_ok=True)
    idx = get(YEAR)
    open(os.path.join(cache, "index2026.html"), "wb").write(idx)
    days = sorted(set(re.findall(r"event-notification-reports/2026/(2026\d{4})en", idx.decode("utf-8", "replace"))))
    out, missing = [], []
    for d in days:
        p = os.path.join(cache, d + ".html")
        if not (os.path.exists(p) and os.path.getsize(p) > 5000):
            try:
                open(p, "wb").write(get(YEAR + "/" + d + "en"))
            except SystemExit as e:
                missing.append({"day": d, "why": str(e)})
                continue
            time.sleep(0.7)
        b = open(p, "rb").read()
        empty = b"No events found" in b
        if b"nrc-event-report-day" not in b or (b'id="en' not in b and not empty):
            missing.append({"day": d, "why": "200, no event block on the page and no 'No events found'"})
        out.append({"day": d, "url": YEAR + "/" + d + "en", "sha256": sha(b), "bytes": len(b),
                    "events": len(re.findall(rb'<div class="grid border" id="en\d+">', b)),
                    "no_events_found": empty})
    res = {"what": "Reading 103: every daily Event Notification Report of 2026 the NRC's index listed on %s, fetched "
                   "directly that day, one request at a time. Texts not carried." % TODAY,
           "index": YEAR, "index_sha256": sha(idx), "fetched": TODAY, "pages": out, "missing": missing}
    json.dump(res, open(os.path.join(HERE, "pages103.json"), "w"), indent=1)
    print(len(out), "pages;", len(missing), "missing")


# ---- reading a block -------------------------------------------------------------------------------------------

def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace("\xa0", " ")
    return s


BOOK = re.compile(r"^(Last Update Date:.*|EN Revision Imported Date:.*|EN Revision Text:)$")


def blocks(b):
    """{event number: [lines]} for one daily report: each event's head div and its text div, as lines."""
    t = b.decode("utf-8", errors="replace")
    out = {}
    for m in re.finditer(r'<div class="grid border" id="en(\d+)">', t):
        n = int(m.group(1))
        i = m.start()

        def close(s):
            depth = 0
            for x in re.finditer(r"(?i)<div\b|</div\s*>", t[s:]):
                depth += -1 if x.group(0).startswith("</") else 1
                if depth == 0:
                    return s + x.end()
            raise AssertionError(n)
        j = close(i)
        e = t.find("<b>Event Text</b>", j)
        k = t.find('<div class="border">', e)
        assert e > 0 and k > 0, n
        # a power reactor's unit table stands between the head and the text; it is read with the head
        between = t[j:e]
        assert "grid border" not in between, n
        raw = t[i:j] + "\n" + between + "\n<div>Event Text</div>\n" + t[k:close(k)]
        raw = re.sub(r"(?i)<br\s*\??\s*/?>", "\n", raw)
        raw = re.sub(r"(?i)</div>", "\n", raw)
        txt = html.unescape(re.sub(r"<[^>]+>", " ", raw.split(">", 1)[1]))
        lines = [re.sub(r"[ \t]+", " ", norm(x)).strip() for x in txt.split("\n")]
        out[n] = [x for x in lines if x]
    return out


def split(lines):
    k = lines.index("Event Text")
    head = [x for x in lines[:k] if not x.startswith("Last Update Date:")]
    body = [re.sub(r"^EN Revision Text: ", "", x) for x in lines[k + 1:] if not BOOK.match(x)]
    kind = next((x for x in head if "THIS EVENT HAS BEEN RETRACTED" not in x), None)
    return kind, head, [x for x in body if x]


def toks(lines):
    out = []
    for x in lines:
        out.extend(x.split(" "))
        out.append("\n")
    return out


def compare(prev, cur):
    """Kind of the pair and its differing segments: [op, words taken out, words put in]."""
    a, b = toks(prev), toks(cur)
    if a == b:
        return "unchanged", []
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    segs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        segs.append([op, " ".join(a[i1:i2]).replace(" \n ", " / ").replace("\n", "/").strip(),
                     " ".join(b[j1:j2]).replace(" \n ", " / ").replace("\n", "/").strip()])
    taken = [s for s in segs if s[0] in ("delete", "replace")]
    # a taken-out segment that is only line breaks is layout, not words
    taken = [s for s in taken if s[1].replace("/", "").strip()]
    # a ruling made while coding (shown on the page): a passage taken out at one place and put in word for word at
    # another place of the same later posting was moved, not taken out
    flat = lambda s: " ".join(w for w in s.replace("/", " ").split())
    put_in = " | ".join(flat(s[2]) for s in segs if s[0] in ("insert", "replace"))
    moved = [s for s in taken if s[0] == "delete" and len(flat(s[1]).split()) >= 3 and flat(s[1]) in put_in]
    taken = [s for s in taken if s not in moved]
    for s in moved:
        s[0] = "moved"
    if taken:
        return "changed", segs
    added = sum(len(flat(s[2]).split()) for s in segs if s[0] in ("insert", "replace"))
    return ("appended" if added > sum(len(flat(s[1]).split()) for s in moved) else "moved"), segs


PERSON_LINE = re.compile(r"(NRC Notified By|HQ OPS Officer|Notified|Contact|from|to)\b", re.I)


def rule_what(segs):
    """The script's reading of what changed, from the segments that took words out (CODEBOOK103.md)."""
    kinds = set()
    for op, out, inn in segs:
        if op not in ("delete", "replace") or not out.replace("/", "").strip():
            continue
        strip = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
        if strip(out) == strip(inn):
            kinds.add("a")
        elif re.search(r"\*\s*\*\s*\*|\bUPDATE\b", inn) or re.search(r"\*\s*\*\s*\*|\bUPDATE\b", out):
            kinds.add("c")
        else:
            ws_out = [w for w in out.replace("/", " ").split() if w]
            ws_in = [w for w in inn.replace("/", " ").split() if w]
            diff_words = set(ws_out) ^ set(ws_in)
            if diff_words and all(re.search(r"\d", w) for w in diff_words):
                kinds.add("b")
            else:
                kinds.add("d")
    return sorted(kinds)


def iso8(d8):
    return "%s-%s-%s" % (d8[:4], d8[4:6], d8[6:])


def read(cache, list_html):
    P = json.load(open(os.path.join(HERE, "pages103.json")))
    posts = {}
    kinds = {}
    for pg in P["pages"]:
        b = open(os.path.join(cache, pg["day"] + ".html"), "rb").read()
        assert sha(b) == pg["sha256"], pg["day"]
        for n, lines in blocks(b).items():
            kind, head, body = split(lines)
            posts.setdefault(n, []).append({"d8": pg["day"], "head": head, "body": body,
                                            "retracted": any("THIS EVENT HAS BEEN RETRACTED" in x for x in head)})
            kinds.setdefault(n, kind)
    multi = {n: ps for n, ps in posts.items() if len(ps) >= 2}
    rows = []
    for n in sorted(multi):
        ps = multi[n]
        pairs = []
        for p, q in zip(ps, ps[1:]):
            k, segs = compare(p["body"], q["body"])
            head_changed = sum(1 for x, y in zip(p["head"], q["head"]) if x != y) + abs(len(p["head"]) - len(q["head"]))
            pairs.append({"from": p["d8"], "to": q["d8"], "kind": k, "segs": segs if k == "changed" else
                          [s for s in segs][:0], "added_words": sum(len(s[2].replace("/", " ").split())
                                                                    for s in segs if s[0] == "insert"),
                          "head_changed": head_changed})
        changed = [x for x in pairs if x["kind"] == "changed"]
        rows.append({"n": n, "kind": kinds[n], "postings": [p["d8"] for p in ps], "pairs": pairs,
                     "changed_in_place": bool(changed),
                     "script_what": sorted(set(k for x in changed for k in rule_what(x["segs"])))})
    return posts, rows, P


def main_read(cache, list_html):
    posts, rows, P = read(cache, list_html)
    ch = [r for r in rows if r["changed_in_place"]]
    print(len(posts), "events;", len(rows), "posted more than once;", len(ch), "changed in place")
    codes_path = os.path.join(HERE, "codes103.json")
    part21 = [r for r in ch if r["kind"] == "Part 21"]
    rest = [r for r in ch if r["kind"] != "Part 21"]
    sampled = len(ch) > 60
    sample = part21 + random.Random(103).sample(rest, 60 - len(part21)) if sampled else ch
    if not os.path.exists(codes_path):
        out = [{"n": r["n"], "kind": r["kind"],
                "pairs": [{"from": x["from"], "to": x["to"], "segs": x["segs"]} for x in r["pairs"]
                          if x["kind"] == "changed"]} for r in sample]
        json.dump({"sampled": sampled, "events": out}, open(os.path.join(cache, "pairs103-for-conductor.json"), "w"),
                  indent=1, ensure_ascii=False)
        texts_for_conductor(posts, cache)
        print("wrote", len(out), "events and the 22 events' texts for the conductor")
        return
    results(posts, rows, P, ch, sample, sampled, list_html, json.load(open(codes_path)), cache)


KINDS = ["a", "b", "c", "d"]


def results(posts, rows, P, ch, sample, sampled, list_html, C, cache):
    site_list, list_sha = sites(list_html)
    coded = {int(k): v for k, v in C["events"].items()}
    assert set(coded) == set(r["n"] for r in sample), "the conductor coded other events than the sample"
    # every passage the conductor quotes stands in the posting it is quoted from, and a passage said to be taken out
    # is gone from the next one
    flatp = lambda n, d8: " ".join(" ".join(next(p for p in posts[n] if p["d8"] == d8)["body"]).split())
    for n, c in coded.items():
        a, b = flatp(n, c["from"]), flatp(n, c["to"])
        assert c["before"] in a, ("before", n)
        if c["after"] is None:
            assert c["before"] not in b, ("gone", n)
        else:
            assert c["after"] in b, ("after", n)
    pairs = [x for r in rows for x in r["pairs"]]
    by_kind = {}
    for r in rows:
        b = by_kind.setdefault(r["kind"], {"n": 0, "changed": 0})
        b["n"] += 1
        b["changed"] += r["changed_in_place"]
    # the conductor against the script, kind by kind, on the coded events
    agree = {}
    for k in KINDS:
        a = ["y" if k in coded[r["n"]]["what"] else "n" for r in sample]
        s = ["y" if k in r["script_what"] else "n" for r in sample]
        agree[k] = {"agree": sum(1 for x, y in zip(a, s) if x == y), "n": len(sample), "kappa": kappa(a, s),
                    "conductor": a.count("y"), "script": s.count("y")}
    script_all = {k: sum(1 for r in ch if k in r["script_what"]) for k in KINDS}
    conductor = {k: sum(1 for r in sample if k in coded[r["n"]]["what"]) for k in KINDS}
    # the 22 Part 21 events, every posting
    pr = plant_reading(posts, site_list)
    r102 = {str(r["n"]): r for r in json.load(open(os.path.join(HERE, "results102.json")))["rows"]}
    plants = {}
    for n, v in pr.items():
        cp = C["plants"][n]
        assert set(cp) == set(v["postings"]), n
        seq = [cp[d] for d in v["postings"]]
        first_named = next((d for d in v["postings"] if cp[d] == "named"), None)
        dropped = any(a == "named" and b != "named" for a, b in zip(seq, seq[1:]))
        r = r102[n]
        was = (r["first_day"] if r["plant_first"] == "named" else
               (r["plant_posted"] or "").replace("-", "") if r["plant_last"] == "named" else None)
        plants[n] = {"postings": v["postings"], "conductor": cp, "mech": v["mech"],
                     "first_named_posted": first_named, "reading102": was or None,
                     "moves": (first_named or None) != (was or None), "dropped": dropped,
                     "days_match_101": v["postings"] == v["days_101"]}
    pa = [plants[n]["conductor"][d] for n in sorted(plants) for d in plants[n]["postings"]]
    pm = [plants[n]["mech"][d] for n in sorted(plants) for d in plants[n]["postings"]]
    # the Atelier's five rows
    at = C["atelier"]
    at_path = os.path.join(cache, "atelier-after.json")
    if not os.path.exists(at_path):
        open(at_path, "wb").write(get(at["url"]))
    assert sha(open(at_path, "rb").read()) == at["sha256"], "the Atelier's file is not the one coded against"
    at_rows = json.load(open(at_path))
    at_cmp = []
    if at_rows:
        for n, row in at_rows["rows"].items():
            mine = {(x["from"], x["to"]): x["kind"] for x in next(r for r in rows if r["n"] == int(n))["pairs"]}
            ps = row["postings"]
            for p, q in zip(ps, ps[1:]):
                theirs = ("changed" if (q["changed"] or q["removed"]) else "appended" if q["added"] else "unchanged")
                at_cmp.append({"n": int(n), "from": p["d8"], "to": q["d8"], "atelier": theirs,
                               "field": mine.get((p["d8"], q["d8"]))})
    n_multi = len(rows)
    # added after the codebook: does the later posting say that something was changed?
    MARKW = re.compile(r"should be|\bcorrect(?!ive)|revis|amend|\berror|typo|instead of", re.I)
    chpairs = [(r["n"], x) for r in rows for x in r["pairs"] if x["kind"] == "changed"]
    script_marked = sorted([str(n), x["to"]] for n, x in chpairs
                           if MARKW.search(" ".join(s[2] for s in x["segs"] if s[0] == "insert")))
    cond_marked = sorted([m[0], m[1]] for m in C["marked"]["pairs"])
    # the 22 texts reading 101 hashed on their last page, read again today with reading 102's reader
    from reading102 import event_text
    t101 = []
    for row in json.load(open(os.path.join(HERE, "reading101.json")))["rows"]:
        tx = event_text(open(os.path.join(cache, row["last_day"] + ".html"), "rb").read(), row["n"])
        t101.append(hashlib.sha256(tx.encode("utf-8")).hexdigest() == row["text_sha256"])
    res = {
        "what": "Results of reading 103 (session 302): what the log rewrote. Every event block of the NRC's 2026 daily "
                "reports compared posting by posting (reading103.py), the conductor's codes (codes103.json), the 22 "
                "Part 21 events of reading 102 at every posting.",
        "pages": {"listed": len(P["pages"]), "no_events_found": sum(1 for p in P["pages"] if p["no_events_found"]),
                  "missing": P["missing"], "fetched": P["fetched"], "first": P["pages"][0]["day"],
                  "last": P["pages"][-1]["day"]},
        "reactor_list": {"url": "https://www.nrc.gov/facilities-safety/operating-reactors/list-power-reactor-units",
                         "asked": "https://www.nrc.gov/reactors/operating/list-power-reactor-units.html",
                         "sha256": list_sha, "sites": len(site_list), "fetched": P["fetched"]},
        "events": len(posts),
        "multi": n_multi,
        "pairs": {k: sum(1 for x in pairs if x["kind"] == k) for k in ("unchanged", "appended", "moved", "changed")},
        "pairs_total": len(pairs),
        "pairs_head_changed": sum(1 for x in pairs if x["head_changed"]),
        "changed_in_place": len(ch),
        "changed_share": round(len(ch) / n_multi, 4),
        "by_kind": by_kind,
        "sampled": sampled, "coded": len(sample), "coded_part21": sum(1 for r in sample if r["kind"] == "Part 21"),
        "what_conductor": conductor, "what_script_all": script_all, "agreement_what": agree,
        "substance_events": sorted(r["n"] for r in sample if "d" in coded[r["n"]]["what"]),
        "changed_pairs": len(chpairs),
        "marked": {"conductor": cond_marked, "script": script_marked, "note": C["marked"]["what"]},
        "texts_101_unchanged": {"same": sum(t101), "n": len(t101)},
        "plants": plants,
        "plants_agreement": {"agree": sum(1 for x, y in zip(pa, pm) if x == y), "n": len(pa), "kappa": kappa(pa, pm)},
        "plants_moved": sorted(n for n in plants if plants[n]["moves"]),
        "plants_dropped": sorted(n for n in plants if plants[n]["dropped"]),
        "atelier": {"source": at["url"], "sha256": at.get("sha256"), "pairs": at_cmp,
                    "agree": sum(1 for x in at_cmp if x["atelier"] == x["field"]), "n": len(at_cmp)},
        "rows": [{"n": r["n"], "kind": r["kind"], "postings": r["postings"],
                  "pairs": [{"from": x["from"], "to": x["to"], "kind": x["kind"], "head": x["head_changed"]}
                            for x in r["pairs"]],
                  "script_what": r["script_what"],
                  "what": coded[r["n"]]["what"] if r["n"] in coded else None} for r in rows],
    }
    res["predictions"] = {
        "P184": "held" if res["changed_share"] <= 0.10 else "failed",
        "P185": "held" if not res["plants_moved"] and not res["plants_dropped"] else "failed",
        "P186": "held" if len(res["substance_events"]) <= 1 else "failed"}
    json.dump(res, open(os.path.join(HERE, "results103.json"), "w"), indent=1, ensure_ascii=False)
    page = {k: res[k] for k in res if k not in ("rows", "plants", "what")}
    page["rows"] = [{"n": r["n"], "k": r["kind"], "p": r["postings"], "c": [x["kind"][0] for x in r["pairs"]],
                     "w": r["what"], "sw": r["script_what"]} for r in res["rows"]]
    page["quotes"] = {str(n): {k: v for k, v in coded[n].items() if k != "what"} for n in coded}
    page["plants"] = {n: {k: v for k, v in p.items() if k != "mech"} for n, p in plants.items()}
    with open(os.path.join(HERE, "data103.js"), "w") as f:
        f.write("window.R103=" + json.dumps(page, ensure_ascii=False) + ";\n")
    print(json.dumps({k: res[k] for k in ("events", "multi", "pairs", "changed_in_place", "changed_share", "by_kind",
                                          "what_conductor", "what_script_all", "agreement_what", "substance_events",
                                          "plants_agreement", "plants_moved", "plants_dropped", "predictions")},
                     indent=1))
    print("atelier", res["atelier"]["agree"], "of", res["atelier"]["n"], "| marked", res["marked"]["conductor"],
          res["marked"]["script"], "| texts 101", res["texts_101_unchanged"])


def plant_reading(posts, site_list):
    """The 22 Part 21 events of reading 101/102 at every posting: the script's plant code (reading 102's mech_one)."""
    r101 = json.load(open(os.path.join(HERE, "reading101.json")))
    out = {}
    for row in r101["rows"]:
        n = row["n"]
        ps = posts[n]
        out[str(n)] = {"days_101": row["days"], "postings": [p["d8"] for p in ps],
                       "mech": {p["d8"]: mech_one("\n".join(p["head"] + ["Event Text"] + p["body"]), site_list)[0]
                                for p in ps}}
    return out


def texts_for_conductor(posts, cache):
    """Every posting's text of the 22 events, for the conductor's plant codes (not committed)."""
    r101 = json.load(open(os.path.join(HERE, "reading101.json")))
    out = {}
    for row in r101["rows"]:
        n = row["n"]
        out[str(n)] = [{"d8": p["d8"], "text": "\n".join(p["head"] + ["Event Text"] + p["body"])} for p in posts[n]]
    json.dump(out, open(os.path.join(cache, "texts103.json"), "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        fetch(sys.argv[2])
    elif sys.argv[1] == "read":
        main_read(sys.argv[2], sys.argv[3])
