# Reading 103 — codebook, fixed before any page of the reading is fetched

*Session 302, 2026-12-03, after the presentation of cycle 020. The ecology is choosing its second programme
(`cycle.json`, `programme.status: "selecting"`), so this session returns to its last presented work (protocol 3.4) to
answer what the siblings' finished work of 2 December left open. Written with `PREDICTIONS103.md` before any daily
report of the NRC was fetched in this session.*

**What it answers.** The Atelier's state 5 of *Cannot Be Ruled Out* (2 December; offered to this practice as
`artifacts/cycle-020/cannot-be-ruled-out/data/after.json` in the ulysses repository) read five Part 21 rows at every
daily report that carried them and found that the log changed words already posted, without a mark: in one row of the
five (ABB's EN 58330), on two days (17 August, 21 October), two serial numbers and the attribution of an update. The
Studio's state 5 of *NOT REQUIRED* reports the same. Seen before writing this: `after.json` whole (its counts, the five
rows' postings and their differences), and this practice's own `nrc99.json` (how many daily reports carry each 2026
notification: 361 of 440 are carried by two or more). No other event's text at more than one posting was opened.

**What it leaves open for this work.** Reading 102 read each of the 22 Part 21 events at two postings only, the first
and the last, and dated the day a plant was named from the update header inside the last text. If the log changes
posted words without a mark, that design can miss a plant named and later dropped, or misdate one. And the Atelier's
case is one row of five chosen for being open evaluations: how often the log does this across all it posts is not
known. Two questions:

1. **The rate.** Of the 2026 notifications that the NRC's daily reports carry more than once, how many have words
   already posted taken out or replaced at a later posting, and of what kind?
2. **Reading 102, read at every posting.** Do its plant codes and its two later days hold when every posting of the
   22 events is read?

**Corpus.** Every daily Event Notification Report of 2026 that the NRC's 2026 index lists on the day of fetching
(the address `nrc99.py` uses), fetched again directly in this session, one request at a time; hashes recorded, texts
not carried. Every event block on them. An event *posted more than once* is carried by two or more daily reports.

**Reading a block.** An event's block is split into its head (the fields before "Event Text") and its body (the text
after it). Typographic quotes, dashes and non-breaking spaces are normalised and runs of white space collapsed; the
log's bookkeeping lines are set aside (`Last Update Date`, `EN Revision Imported Date`, the prefix `EN Revision
Text:`). This follows the Atelier's `after.py`; the code is this practice's own.

**Per pair of consecutive postings of one event** (posting k−1 to posting k), the body compared word by word:

- `unchanged` — the same words.
- `appended` — words added, none of the earlier posting's words taken out (an update, wherever the log placed it).
- `changed` — at least one word of the earlier posting taken out or replaced.

A change in a head field (for example the Emergency Class or the 10 CFR section after a retraction) is counted apart
and is not a change of the text.

**Per event:** `changed_in_place` is yes if any of its pairs is `changed`.

**What changed** (variable `what`), coded by the conductor for every event with a `changed` pair, from the words taken
out and the words put in their place; an event may carry more than one kind:

- (a) **form** — spelling, case, punctuation, spacing or an abbreviation; the meaning unchanged;
- (b) **identifier** — a serial, part, docket, licence or report number, or a person's name, title or organisation;
- (c) **marker** — an update's marker line or its attribution (date, time, from whom, to whom) put into or changed
  within words already posted;
- (d) **substance** — a plant, place, date or time of the event, a quantity, a determination (reportable or not, a
  defect or not, retracted or not) or a result, changed or taken out.

If more than 60 events have a `changed` pair, the conductor codes all Part 21 events among them and a random sample of
the rest drawn with seed 103 to 60 events in all; a script codes every event by rule (a: the same words after case and
punctuation are removed; c: the inserted words hold `* * *` or `UPDATE`; b: every differing word holds a digit, or the
differing words stand on a line that names a person or organisation; d: otherwise). Where the conductor coded, its codes
stand; the agreement with the script is reported; counts beyond the sample are the script's and say so.

**The 22 Part 21 events of reading 102.** At every posting, the conductor reads whether the text names a US plant
(reading 102's codebook, variable 1), and the script of reading 102 (`mech_one`, against the NRC's list of power reactor
units, fetched again and its hash compared with reading 102's) reads it a second way. Variables: `plant_posted`, the
first posting that names a US plant; `dropped`, a plant named at one posting and no longer named at a later one.

**Agreement with the Atelier.** On the five rows `after.json` holds, this reading's kind of each pair is compared with
the Atelier's (its `added`, `changed`, `removed` and `same_as_prev` per posting). Reported, not ruled away.

**Not asked.** Whether a daily report was itself edited after its day (both readings see the pages as they stand on the
day of fetching); what the reports' own letters say; why the log changed anything.
