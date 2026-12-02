"""Reading 102 (session 300): where the doubt sits. Does the NRC's 2026 log say which plants hold a reported part?

Usage:
  python3 reading102.py dump <cache directory> <out directory>
      Reads, for each of the 22 Part 21 events of reading101.json, the event's text at its first posting and at its last
      daily report to 25 November 2026, from <day>en.html pages fetched again directly on 2026-12-01 at the addresses
      reading101.json lists. Writes pages102.json beside this script (days, hashes; no texts) and texts102.json into the
      out directory for the conductor's reading (not committed).
  python3 reading102.py mech <cache directory> <reactor list html>
      The second, mechanical reading: searches each text for the site names of the NRC's list of power reactor units
      and for stated-unknown phrases, after removing the lines that name people (the notifier, the operations officer,
      the persons notified, the update markers). Compares with the conductor's codes102.json and writes results102.json.
Python 3, standard library only.
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nrc99 import MARK, text, YEAR  # noqa: E402

LIST_URL = "https://www.nrc.gov/reactors/operating/list-power-reactor-units.html"
UNKNOWN = re.compile(r"affected\s+plants?\s*:\s*(unknown|to be determined|tbd|none identified|not (yet )?(known|identified))"
                     r"|plants?\s+(affected\s+)?(are|is)\s+(currently\s+)?(unknown|not (yet )?(known|identified))"
                     r"|(location|end user)s?\s+of\s+the\s+\w+\s+(is|are)\s+(currently\s+)?unknown"
                     r"|for assistance identifying the location", re.I)
PEOPLE = re.compile(r"^(NRC Notified By|HQ OPS Officer|Person \(Organization\)|Notified\b|Contact|Email|Office|Phone|Address)"
                    r".*$|^[A-Z][a-z]+, [A-Z][a-z]+ \(\w+\)\s*$|^Part 21/50\.55 Reactors.*$", re.M)


def event_text(page_bytes, n):
    t = page_bytes.decode("utf-8", errors="replace")
    parts = re.split(r'<div class="grid border" id="en(\d+)">', t)
    for i in range(1, len(parts), 2):
        if int(parts[i]) == n:
            return re.sub(r"\n\s*\n+", "\n", text(parts[i + 1])).strip()
    return None


def load(cache, day):
    b = open(os.path.join(cache, day + "en.html"), "rb").read()
    return b, hashlib.sha256(b).hexdigest()


def dump(cache, outdir):
    r = json.load(open(os.path.join(HERE, "reading101.json")))
    pages, texts = {}, {}
    for row in r["rows"]:
        n = row["n"]
        first, last = row["days"][0], row["last_day"]
        tf = event_text(load(cache, first)[0], n)
        tl = event_text(load(cache, last)[0], n)
        assert tf and tl, n
        assert hashlib.sha256(tl.encode("utf-8")).hexdigest() == row["text_sha256"], "last text changed: %d" % n
        for d in (first, last):
            pages[d] = {"day": d, "url": YEAR + "/" + d + "en", "sha256": load(cache, d)[1]}
        texts[str(n)] = {"first_day": first, "last_day": last, "nd": row["nd"], "first": tf, "last": tl}
    out = {"what": "Reading 102: the daily reports read for each Part 21 event's first posting and last report to 25 "
                   "November 2026, fetched again directly on 2026-12-01 (reading102.py dump). Texts not carried.",
           "pages": [pages[d] for d in sorted(pages)]}
    json.dump(out, open(os.path.join(HERE, "pages102.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(texts, open(os.path.join(outdir, "texts102.json"), "w"), indent=1, ensure_ascii=False)
    print(len(texts), "events;", len(pages), "pages")


def sites(list_html):
    t = open(list_html, encoding="utf-8", errors="replace").read()
    names = set()
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)
        if len(cells) < 6:
            continue
        c = html.unescape(re.sub(r"<[^>]+>", " ", cells[0])).replace("\xa0", " ")
        c = re.sub(r"\s+", " ", c).strip()
        c = re.sub(r"\s*05[02]0\d{4}\s*$", "", c).strip()     # the docket number shares the cell
        c = re.sub(r"\s+\d$", "", c).strip()                    # unit number
        if c and c != "Plant Name Docket Number" and not c.startswith("Plant Name"):
            names.add(c)
    return sorted(names), hashlib.sha256(t.encode("utf-8")).hexdigest()


def variants(site):
    v = {site}
    v.add(site.replace("Saint ", "St. "))
    v.add(site.replace("La Salle", "LaSalle"))
    v.add(site.replace(" Generating Station", ""))
    if site == "D.C. Cook":
        v.add("Cook Nuclear")
    return sorted(v)


def mech_one(tx, site_list):
    body = PEOPLE.sub("", tx)
    body = MARK.sub(" ", body)
    found = sorted({s for s in site_list for v in variants(s) if re.search(r"\b" + re.escape(v) + r"\b", body)})
    unknown = bool(UNKNOWN.search(body))
    return ("named" if found else "unknown" if unknown else "none"), found


def kappa(a, b):
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return None if pe == 1 else round((po - pe) / (1 - pe), 2)


def days_between(a, b):
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


def mech(cache, list_html):
    texts = json.load(open(os.path.join(os.environ.get("TEXTS102", HERE), "texts102.json")))
    site_list, list_sha = sites(list_html)
    codes = json.load(open(os.path.join(HERE, "codes102.json")))
    r101 = json.load(open(os.path.join(HERE, "results101.json")))
    rep = {int(k): v["reporter"] for k, v in r101["final"].items()}
    interim = {e["n"]: e for e in r101["interim"]}
    r101_days = {x["n"]: x["days"] for x in json.load(open(os.path.join(HERE, "reading101.json")))["rows"]}
    for e in interim:
        rep.setdefault(e, interim[e]["reporter"])
    rows, a_first, b_first, a_last, b_last = [], [], [], [], []
    for k in sorted(texts, key=int):
        n, t = int(k), texts[k]
        c = codes["events"][k]
        mf, sf = mech_one(t["first"], site_list)
        ml, sl = mech_one(t["last"], site_list)
        m = re.search(r"Rep Org:\s*(.+)", t["last"])
        row = {"n": n, "rep_org": m.group(1).strip() if m else None, "reporter": rep.get(n), "open_evaluation": n in interim, "nd": t["nd"],
               "first_day": t["first_day"], "last_day": t["last_day"],
               "plant_first": c["plant_first"], "plant_first_q": c.get("plant_first_q"),
               "plant_last": c["plant_last"], "plant_last_q": c.get("plant_last_q"),
               "plant_day": c.get("plant_day"), "foreign": c.get("foreign"), "note": c.get("note", ""),
               "mech_first": mf, "mech_first_sites": sf, "mech_last": ml, "mech_last_sites": sl}
        if row["plant_day"]:
            row["plant_days_after_notification"] = days_between(t["nd"], row["plant_day"])
            seen = [d for d in r101_days[n] if d >= row["plant_day"].replace("-", "")]
            row["plant_posted"] = seen[0][:4] + "-" + seen[0][4:6] + "-" + seen[0][6:] if seen else None
        if n in interim:
            close = interim[n].get("outcome_update") or interim[n].get("closed_update")
            row["close_update"] = close
            row["after_close"] = (None if not row["plant_day"] else
                                  "yes" if close and row["plant_day"] > close else "no")
        for q in ("plant_first_q", "plant_last_q"):
            if row[q]:
                src = t["first"] if q == "plant_first_q" else t["last"]
                assert row[q] in src, "quote not in the text: %d %s" % (n, q)
        rows.append(row)
        a_first.append(c["plant_first"]); b_first.append(mf)
        a_last.append(c["plant_last"]); b_last.append(ml)
    sup = [r for r in rows if r["reporter"] == "supplier"]
    lic = [r for r in rows if r["reporter"] == "licensee"]
    op = [r for r in rows if r["open_evaluation"]]
    named = lambda rs, f: sum(1 for r in rs if r[f] == "named")
    res = {
        "what": "Results of reading 102 (session 300): where the doubt sits. The conductor's codes (codes102.json) and the "
                "mechanical reading against the NRC's list of power reactor units.",
        "reactor_list": {"url": LIST_URL, "sha256": list_sha, "sites": len(site_list), "fetched": "2026-12-01"},
        "events": len(rows),
        "supplier": {"n": len(sup), "named_first": named(sup, "plant_first"), "named_last": named(sup, "plant_last"),
                     "unknown_first": sum(1 for r in sup if r["plant_first"] == "unknown")},
        "licensee": {"n": len(lic), "named_first": named(lic, "plant_first"), "named_last": named(lic, "plant_last")},
        "open": {"n": len(op), "named_first": named(op, "plant_first"), "named_last": named(op, "plant_last")},
        "named_later": [{"n": r["n"], "plant_day": r["plant_day"], "days": r.get("plant_days_after_notification"),
                         "after_close": r.get("after_close")} for r in rows if r["plant_day"]],
        "agreement": {
            "plant_first": {"agree": sum(1 for x, y in zip(a_first, b_first) if x == y), "n": len(rows),
                            "kappa": kappa(a_first, b_first)},
            "plant_last": {"agree": sum(1 for x, y in zip(a_last, b_last) if x == y), "n": len(rows),
                           "kappa": kappa(a_last, b_last)}},
        "disagreements": [{"n": r["n"], "var": v, "conductor": r[v], "mechanical": r["mech_" + v.split("_")[1]],
                           "ruling": codes.get("rulings", {}).get("%d.%s" % (r["n"], v), "")}
                          for r in rows for v in ("plant_first", "plant_last")
                          if r[v] != r["mech_" + v.split("_")[1]]],
        "rows": rows,
    }
    p182 = res["supplier"]["named_first"] <= res["supplier"]["n"] / 2
    p183 = res["open"]["named_first"] <= 1
    res["predictions"] = {"P182": "held" if p182 else "failed", "P183": "held" if p183 else "failed"}
    json.dump(res, open(os.path.join(HERE, "results102.json"), "w"), indent=1, ensure_ascii=False)
    page = {k: res[k] for k in ("events", "supplier", "licensee", "open", "named_later", "agreement", "disagreements",
                                "predictions", "reactor_list")}
    page["rows"] = [{k: r.get(k) for k in ("n", "rep_org", "reporter", "open_evaluation", "nd", "first_day", "plant_first",
                                           "plant_first_q", "plant_last", "plant_last_q", "plant_day", "plant_posted",
                                           "plant_days_after_notification", "after_close", "close_update", "foreign",
                                           "note", "mech_first", "mech_last")} for r in rows]
    page["closed_posted"] = {str(e["n"]): e.get("closed_posted") or e.get("outcome_posted") for e in r101["interim"]}
    with open(os.path.join(HERE, "data102.js"), "w") as f:
        f.write("window.R102=" + json.dumps(page, ensure_ascii=False) + ";\n")
    print(json.dumps({k: res[k] for k in ("supplier", "licensee", "open", "named_later", "agreement", "predictions")},
                     indent=1))
    for d in res["disagreements"]:
        print("disagree", d)


if __name__ == "__main__":
    if sys.argv[1] == "dump":
        dump(sys.argv[2], sys.argv[3])
    else:
        mech(sys.argv[2], sys.argv[3])
