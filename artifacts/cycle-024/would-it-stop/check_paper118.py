#!/usr/bin/env python3
"""Reading 118: hold the figures of the paper and of the summary against the committed results. Standard library only.

    python3 check_paper118.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRES = HERE.parents[2] / "presentations" / "cycle-024"
read = lambda f: json.loads((HERE / f).read_text())
R1, R2, R3, R4 = (read(f"results{n}.json") for n in (115, 116, 117, 118))
LATE, SECOND, CHANCE, TSATE, KINDS, AGAIN = (read(f) for f in ("data118/late.json", "data118/second.json", "data118/chance.json", "data118/tsate.json", "data118/kinds.json", "data117/again.json"))
raw, brief = (PRES / "paper.md").read_text(), (PRES / "SUMMARY.md").read_text()
flat = lambda s: re.sub(r"\s+", " ", s)
paper, summary = flat(raw), flat(brief)
f1, f0, signed = (lambda v: f"{v:.1f}"), (lambda v: f"{v:.0f}"), (lambda v: f"{v:+.1f}".replace("-", "−"))
SHEETS, TAUS = ("west", "greenland"), ("0", "10", "30", "100", "300")
WORDS = {"0": "at once", "10": "in 10 years", "30": "in 30 years", "100": "in 100 years", "300": "in 300 years"}
case = lambda s, stop, d: next(c for c in LATE["sheets"][s]["cases"] if c["stop"] == stop and c["doubling"] == d)
C = {s: case(s, 2026, 100) for s in SHEETS}


def years(s, tau):
    if tau == "300":                                                            # searched by our program only
        return [None if not C[s]["best_case"][tau] else C[s]["best_case"][tau]["years"]]
    runs = [C[s]["best_case"][tau] and C[s]["best_case"][tau]["years"], *(q[s]["years"][tau] for q in SECOND["more_seeds"].values()), SECOND["with_the_other_formula_for_the_autocorrelation"][s]["years"][tau]]
    first = SECOND["sheets"][s]["best_case"].get(tau)
    return runs + [first and first["first"]["total"]]


def ends(s, tau):
    v = years(s, tau)
    return "over 600" if None in v else f"{min(v)} to {max(v)}"


table = lambda *cells: "| " + " | ".join(cells) + " |"
rec, made, fits, G, CEN = R1["records"], R1["made_records"], R1["accounts"], R1["ground"], R3["census"]
slope = lambda r: f"{signed(r['slope'])} ({signed(r['slope_lo'])} to {signed(r['slope_hi'])})"
told = {s: {c["doubling"]: c["years"] for c in R1["stop"][s]["cases"] if c["stop"] == 2026} for s in SHEETS}
false10 = [c["late"]["10"]["false_at_told"] for s in SHEETS for c in LATE["sheets"][s]["cases"] if c["late"]["10"].get("false_at_told") is not None]
better = [-LATE["sheets"][s]["fits"][t]["worse_than_at_once"] for s in SHEETS for t in TAUS[1:]]
W, GR = R2["putting_back"]["west"], R2["putting_back"]["greenland"]
win = R4["winters"]
SCH = R1["schilthorn"]["SCH_5198"]
RULES = ("first years keep their slope", "slope taken off the first years", "stricter")
NAMES = {"first years keep their slope": "the first years keep their slope", "slope taken off the first years": "the slope is taken off the first years too", "stricter": "the errors of both ends count"}
AN, AR = CHANCE["antarctic 2015"], CHANCE["arctic 2025"]
silent = {k: f0(100 - R3["months"][k]["letting_go_whole_record"]) for k in ("arctic", "antarctic")}
verdicts = {k: (v if isinstance(v, str) else v.get("verdict", "held" if v.get("held") else "failed")) for r in (R1, R2, R3, R4) for k, v in r["verdicts"].items()}
held = sum(v == "held" for v in verdicts.values())
sentences = [q["n"] for q in (CEN["how_long"], CEN["by_whose_time"], CEN["who_is_hit"], CEN["asks_or_denies"], CEN["only_the_word"])]
kinds = KINDS["both_readers"]


def sea_rows():
    for name, q in (("Antarctic, to 2015", AN), ("Arctic, to 2025", AR)):
        for how, seasons in (("means", "each month's mean"), ("lines", "each month's own trend")):
            for r in RULES:
                x = q[how][r]
                yield table(name, seasons, NAMES[r], str(x["on_the_record"]), f1(x["any"]), f1(x["as_many_or_more"]) if x["on_the_record"] else "–")


want = [(paper, t) for t in [
    *[table(n, slope(rec[k]), "yes" if rec[k]["speed_up_sounds"] else "no") for n, k in (("West Antarctica, 1979–2023", "long west"), ("Greenland, 1972–2023", "long greenland"), ("West Antarctica, weighed 2003–2026", "weighed west"), ("Greenland, weighed 2003–2026", "weighed greenland"))],
    f"in each of the last {rec['long west']['run_at_end']} years of the long record, Greenland in each of the last {rec['long greenland']['run_at_end']}",
    *[table(w, f1(made["long west"][w]["speed_up"]), f1(made["long greenland"][w]["speed_up"] + 1e-9)) for w in ("in balance", "losing steadily", "following the warming", "feeding on itself")],
    f"still sounds in {f0(R1['afterwards']['weak_end']['west']['speed_up'])} and {f0(R1['afterwards']['weak_end']['greenland']['speed_up'])} of 100", f"differ by {abs(fits['long west']['difference']):.2f} log-likelihood units in each sheet, in opposite directions",
    f"would be {told['west'][100]} years in West Antarctica and {told['greenland'][100]} in Greenland. With a doubling every 25 years it is {told['west'][25]} and {told['greenland'][25]}, with one every 400 years {told['west'][400]} and {told['greenland'][400]}",
    f"by {f1(min(better))} to {f1(max(better))} units better",
    *[table(WORDS[t], *(f1(C[s]["late"][t]["false_at_told"]) for s in SHEETS), *(ends(s, t) for s in SHEETS)) for t in TAUS],
    f"the second program gives {f1(SECOND['sheets']['west']['at_fixed']['10'])} and {f1(SECOND['sheets']['greenland']['at_fixed']['10'])} for ten years, {f1(SECOND['sheets']['west']['at_fixed']['30'])} and {f1(SECOND['sheets']['greenland']['at_fixed']['30'] + 1e-9)} for thirty",
    f"false in {f0(min(false10))} to {f0(max(false10))} of 100 over all {sum(len(LATE['sheets'][s]['cases']) for s in SHEETS)} combinations",
    "(by our program {} and {} years in West Antarctica, {} and {} in Greenland)".format(*(case(s, 2026, d)["best_case"]["30"]["years"] for s in SHEETS for d in (50, 100))),
    f"rank correlation +{G['alaska']['rho']:.2f} in Alaska ({len([b for b in G['alaska']['boreholes'] if b['counts']])} holes) and +{G['alps']['rho']:.2f} in the Swiss Alps ({len([b for b in G['alps']['boreholes'] if b['counts']])})",
    f"warmed by {f1(SCH['before'])} °C a decade until {SCH['near_zero_from']} and by {f1(SCH['after'])} since, and its yearly mean has stood above 0 °C since {SCH['first_above']}",
    f"Of {win['+0.00']['sure']['two_or_more']['n']} spells of two or more such winters none has ended. With the line at −0.02 °C, {win['-0.02']['sure']['two_or_more']['closed_again']} of {win['-0.02']['sure']['two_or_more']['n']} have",
    *sea_rows(), f"of 100 made seas about to let go, {silent['arctic']} in the Arctic and {silent['antarctic']} in the Antarctic keep all seven tests silent",
    f"Of {CEN['counted']} sentences in {CEN['texts']} texts, {sentences[0]} ({CEN['how_long']['per_100']} %) say for how long and {sentences[1]} ({CEN['by_whose_time']['per_100']:.1f} %) by whose time",
    f"Of the {sentences[0]}, {CEN['how_long']['times']['after']} time how long the loss goes on, {CEN['how_long']['times']['back']} how long until the ice is back, and {CEN['how_long']['times']['open']} leave it open. {sentences[2]} sentences name people only as those who will be hit. {sentences[3]} only ask, or deny it. {sentences[4]} have",
    f"kappa of {CEN['agreement']['C and D']['takes the sentence']['kappa']} on which sentences count and {CEN['agreement']['C and D']['for how long']['kappa']} on the span", f"of {R3['full_texts']['counts']['opened']} that could be opened, one says for how long",
    f"of {KINDS['sentences']} of these sentences {kinds['movement']} say the word of a movement (a retreat, a collapse), {kinds['change']} of a change, {kinds['loss']} of a loss and {kinds['follows']} of what follows from it",
    f"West Antarctica still lost {f0(-W['best_ten'])} Gt a year (error {f0(W['best_ten_error'])}), and Greenland gained {f0(GR['best_ten'])} (error {f0(GR['best_ten_error'])})",
    f"stands {AN['means']['stricter']['standard_errors_above_where_2_are_needed'][0]:.2f} standard errors above the first years, where 2 are needed",
    f"(from −{abs(TSATE['at_10_m']['2022']['mean']):.2f} °C in 2022 to +{TSATE['at_10_m']['2025']['mean']:.2f} °C in 2025)", f"stand {TSATE['two_lowest_thermometers_apart']['2025']['mean']:.2f} °C apart in 2025", f"{held} of {len(verdicts)} held",
    f"false in {f0(C['west']['late']['10']['false_at_told'])} % and {f0(C['greenland']['late']['10']['false_at_told'])} % of cases", f"apart takes {ends('west', '30')} and {ends('greenland', '30')} years"]]
want += [(summary, t) for t in [
    f"in {f0(made['long west']['following the warming']['speed_up'])} of 100 records in West Antarctica and in {f0(made['long greenland']['following the warming']['speed_up'] - 0.01)} in Greenland", f"need {told['west'][100]} years in West Antarctica and {told['greenland'][100]} in Greenland",
    f"false in {f0(C['west']['late']['10']['false_at_told'])} of 100 cases in West Antarctica and in {f0(C['greenland']['late']['10']['false_at_told'])} in Greenland", f"takes {ends('west', '30')} years in the one and {ends('greenland', '30')} in the other",
    f"Of {CEN['counted']} sentences that say it of this ice or ground, {sentences[0]} say for how long and {sentences[1]} by whose time", f"{held} of our {len(verdicts)} predictions held"]]
bad = [t for text, t in want if t not in text]
rows = re.findall(r"^\| (P\d+) \| .*? \| \*\*(\w+)", raw, re.M)
sound = {k: {q[h][r]["on_the_record"] for h in ("means", "lines") for r in RULES} for k, q in (("antarctic", AN), ("arctic", AR))}
cited = {d["work"].split(",")[0] for d in read("sources118.json")["documents"].values()}
more = {"the verdicts in the table": rows == list(verdicts.items()), "two or three in the Antarctic": sound["antarctic"] == {2, 3}, "none, one or two in the Arctic": sound["arctic"] == {0, 1, 2},
        "every single open winter at 0 °C was followed by a closed one": win["+0.00"]["sure"]["single"]["closed_again"] == win["+0.00"]["sure"]["single"]["n"] == int(re.search(r"each of (\d+) single winters", paper).group(1)) and not win["+0.00"]["sure"]["two_or_more"]["closed_again"],
        "the late accounts fit no worse": min(better) > 0, "every work read for the paper is cited in it": all(raw.count(c.split()[0]) >= 2 for c in cited), "no gap left": "{{" not in raw + brief,
        "one line for the programme": sum(x.startswith("For the programme: ") for x in brief.split("\n")) == 1, "the last line is the next step": brief.strip().split("\n")[-1].startswith("Next step: ")}
bad += [k for k, ok in more.items() if not ok]
print(len(want) + len(more), "checks of the paper and the summary,", len(bad), "failed", *bad, sep="\n" if bad else " ")
raise SystemExit(bool(bad))
