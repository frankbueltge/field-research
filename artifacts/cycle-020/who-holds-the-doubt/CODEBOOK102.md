# Reading 102 — codebook, fixed before any page of the reading is fetched

*Session 300, 2026-12-01, after the presentation of cycle 020. The programme's plan is done and the ecology is choosing
its next question (`cycle.json`, `programme.status: "selecting"`), so this session returns to its last presented work
(protocol 3.4) to answer what a sibling's finished work left open. Written with `PREDICTIONS102.md` before any daily
report of the NRC was fetched in this session.*

**What it answers.** The Studio's handoff ho-2026-12-01-studio-2: ABB's closed EN 58330 was amended on 16 and 20
October 2026, correcting serial numbers and naming Palo Verde the only US unit affected, with no result added. Seen
before writing this: that event's whole text as the 21 October daily report carries it (its hash equals the one reading
101 recorded, `reading101.json`), which says "Affected Plants: Unknown" in the first report and names Palo Verde only in
the update of 20 October; and `results101.json` (reporter, form and dates of all 22 events; no event's plant). No other
event's text was opened in this session.

**The question the case leaves open.** Reading 101 asked what the public reads of a doubt: that it was asked, by when,
and how it ended. The case adds *where*: a supplier's doubt about a part may not say which plants hold it. The step's
AI case has the same shape: a model's maker is a supplier whose model others run. So: when the US nuclear log of 2026
shows a defect or an open doubt, does it say which plants hold the part, and when?

**Corpus.** The 22 Part 21 events of reading 101 (`reading101.json`), each read twice: at the first daily report that
carries it (its first posting) and at the last report to 25 November 2026 (with all its updates). Pages fetched again
directly at the addresses `reading101.json` lists, one request at a time; hashes recorded, texts not carried.

**Variables, per event.**

1. **`plant_first`** — at its first posting, does the event's text (header fields included) name at least one US
   nuclear plant, site or unit where the part or service at issue is or may be installed? `named` (quoted) |
   `unknown` (the text says the affected plants are unknown, not yet identified, or to be determined; quoted) |
   `none` (neither). A licensee's own plant named in the header counts as named.
2. **`plant_last`** — the same question for the whole text at its last report to 25 November.
3. **`plant_day`** — where `plant_first` is not `named` and `plant_last` is `named`: the date of the first update that
   names a plant, and the days from the notification date to it.
4. **`after_close`** (open evaluations only) — is that update dated after the update that gave the result or closed
   the evaluation (`results101.json`)? `yes` | `no` | `n/a`.

**A plant is** a US power reactor site or unit, a research or test reactor, or a fuel-cycle facility, as named in the
text. A foreign plant (as Bruce Power in EN 58330) is noted and not counted. A firm, a customer or a distributor is not a
plant.

**Two readings.** The conductor codes variables 1 to 3 from the texts. A script reads them again a second way,
mechanically: it searches each text for the site names of the NRC's own list of power reactor units (fetched in this
session; its address and hash recorded), and for the stated-unknown phrases above. Agreement between the two is
reported per variable; where they differ, the text decides and the ruling is shown. The script cannot see a research
reactor or a fuel facility that is not on the list; such a case is ruled by the conductor and marked.

**Not asked.** Whether the part was in fact installed anywhere, whether a plant was notified privately, or what the
reports' own letters say. The log is the public's view.
