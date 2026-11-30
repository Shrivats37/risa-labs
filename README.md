# CampusFest Delhi NCR 2027 — Attendee Growth

**RISA Labs Growth APM assignment · Challenge A (Attendee Growth)**

Deployed Link: https://risa-growth-center-vercel.vercel.app/

| Deliverable | File / link |
|---|---|
| Three-slide strategy | `CampusFest-Growth-Strategy-Trishant.pdf` |
| Working product | `index.html` — the Growth Center (dashboard + campaign & task management + embedded AI copilot) |
| Serverless AI proxy | `api/chat.js` (optional, for a Vercel deploy) |
| This README | `README.md` |

---

## 1. The short version

CampusFest 2025 drew **2,050 verified external visitors** on **₹2.74L** of net marketing spend. It hit
**101%** of its lead-generation goal but only **88%** of its registration goal and **93%** of its attendance
goal. The problem was never reach. It was that **55% of the budget sat in the two channels that converted
worst**, and **23% of confirmed registrants never turned up**.

The plan for Delhi NCR 2027 targets **7,671 attendees (base)** and **8,710 (stretch)** on a **₹9.00L** budget
— 3.7–4.2× the attendance on 3.3× the money, with blended cost per attendee **falling** from ₹134 to
₹117 / ₹103.

The decomposition matters more than the headline:

| Step | Attendees | Δ |
|---|---:|---:|
| 2025 actual | 2,050 | |
| + 3.28× budget, 2025 channel mix | 4,749 | +2,699 |
| + reallocated channel mix | 6,980 | **+2,231** |
| + leak repair (base case) | 7,671 | +691 |
| + full bets (stretch case) | 8,710 | +1,039 |

**Reallocating the mix is worth almost as much as tripling the budget, and it costs nothing.** That is the
single most important finding in the source pack.

---

## 2. Data sources

### Provided (evidence)
`Attendee Dataset.xlsx` — the RISA source pack for CampusFest 2025, a fictional two-day event on
12–13 April 2025 with records from 15 January to 20 April 2025. Sheets used: `Event`, `Targets`,
`Campaigns`, `Daily Marketing`, `People`, `Interest and Engagement`, `Registrations`,
`Registration History`, `Check-ins`.

### External (sourced, cited on slide 1)
- **AISHE 2023-24**, Ministry of Education — Delhi higher-education enrolment **12,34,958**.
  <https://dashboard.aishe.gov.in/>
- **DMRC, 2025 annual release** — Delhi Metro: 416.5 km, 303 stations, **64.6 lakh** average daily
  passenger journeys in 2025, 99.95% train punctuality in 2026.

### Simulated (assumption, clearly flagged in the product)
The 2026-27 campaign-to-date figures in the Growth Center — 13 weeks of weekly actuals across 7 campaigns,
plus the task list and experiment readings. These are generated from the 2025 per-channel rates with
deliberate mid-flight variance, so the dashboard and the copilot have real problems to diagnose. The
product labels this in `meta.data_note` and the copilot is instructed to distinguish it from measured 2025
results.

---

## 3. Reading the source pack correctly

The dataset contains deliberate traps. Three corrections change the headline number; a fourth changes how
you read reach.

**1. Deduplicate on stable IDs.** The read-me states that exact records repeat after an import retry.
Raw → deduplicated: check-ins 3,390 → 3,370, registration history 5,911 → 5,907, daily marketing 483 → 481.

**2. Only `admitted` + `verified` establishes attendance.** Of 3,370 deduplicated admission events, 3,290
are admitted+verified (50 denied, 30 pending/unverified). Those 3,290 events resolve to **2,090 distinct
people** — one person can be scanned more than once, and 725 people attended on both days.

**3. Only `external` person types count.** 40 of those 2,090 are internal, staff or test identities,
leaving **2,050 verified external visitors**.

> Reporting the raw row count (3,390) overstates attendance by **65%**.

**4. Reach is not people.** Summed `reported_reach` across all campaigns is **666,297** against **3,625**
distinct identified people. The field guide says cross-day identity overlap is not supplied, so summing it
is meaningless. Any plan built on "we reached 6.6 lakh" is built on nothing.

Two further rules applied throughout: registration status is the **latest `effective_at` version per
`registration_id`** (2.08 versions per registration on average; 36 registrations cancelled and then
re-confirmed), and marketing spend is the **net** ledger figure — 4 rows are negative vendor credits
totalling −₹6,500.

### The corrected 2025 funnel

| Stage | Count | Carry | Lost |
|---|---:|---:|---:|
| Landing-page sessions (anonymous) | 24,645 | | |
| Registration form starts | 5,548 | 22.5% | 19,097 |
| Completed registrations | 2,800 | **50.5%** | 2,748 |
| Confirmed | 2,500 | 89.3% | 300 |
| Verified attendees | 1,925 | **77.0%** | 575 |
| + unattributed walk-ins | 125 | | |
| **Total verified external visitors** | **2,050** | | |

Against goals: identified 3,625 / 3,600 (**101%**), registrations 2,800 / 3,200 (**88%**),
verified visitors 2,050 / 2,200 (**93%**). Net spend ₹2,74,000 of a ₹3,00,000 approved budget.
Blended CPA **₹134**.

### Per-channel results, 2025

| Channel | Spend | Share | Identified | Registered | Confirmed | Attended | CPL | **CPA** | id→reg | conf→att |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| College Partnerships | ₹31,000 | 11% | 500 | 450 | 420 | 385 | ₹62 | **₹81** | 90.0% | **91.7%** |
| Student Referrals | ₹19,000 | 7% | 410 | 350 | 320 | 275 | ₹46 | **₹69** | 85.4% | 85.9% |
| Organic Search | ₹14,000 | 5% | 290 | 250 | 225 | 195 | ₹48 | **₹72** | 86.2% | 86.7% |
| Community Groups | ₹16,000 | 6% | 250 | 200 | 185 | 165 | ₹64 | **₹97** | 80.0% | 89.2% |
| Campus Ambassadors | ₹42,000 | 15% | 600 | 520 | 480 | 390 | ₹70 | **₹108** | 86.7% | 81.2% |
| Paid Social | ₹93,000 | **34%** | 960 | 680 | 580 | 340 | ₹97 | **₹274** | 70.8% | **58.6%** |
| Creator Partners | ₹59,000 | **22%** | 490 | 350 | 290 | 175 | ₹120 | **₹337** | 71.4% | **60.3%** |
| Walk-ins | ₹0 | — | 125 | 0 | 0 | 125 | — | ₹0 | — | — |

Paid Social and Creator Partners took **55% of spend** and returned **25% of attendance**. The five
relationship channels took 45% and returned 69%.

### Four findings that drive the strategy

1. **The biggest leak is after the money is spent.** 2,500 people confirmed; 1,925 came. Those 575
   no-shows were already fully paid for.
2. **Nurture email did nothing.** 1,400 sends, 992 opens, 409 clicks — and a show-up rate of **69.0%**
   against **68.7%** for registrants who received nothing. A 0.3pp difference on n=700 is noise.
3. **Commitment artifacts predict attendance; contact volume does not.** Registrants who downloaded the
   brochure showed up at **74.7%** vs **61.9%** without (+12.8pp). Registrants who submitted a question
   showed up at **79.4%** vs **68.0%** (+11.4pp). Show-up also rises with engagement depth: 61.3% at two
   recorded actions, 77.7% at six to eight.
4. **The good channel was not saturated; the bad one was.** Paid Social CTR decayed **2.72% → 1.67% →
   1.33%** across February, March and April as cumulative spend grew. College Partnerships CTR over the
   same months **rose** 4.05% → 4.56% → 4.41% → 4.67%. The channel we under-funded still had headroom.

Also observed and used: day-1 attendance 1,430 vs day-2 1,345, with 725 people attending both days
(both-day rate 35.4%); a day-1 admission spike of **400 people in the 18:00 hour** against a 160–180
baseline; 229 people opted out; and form abandonment of 5,548 starts → 2,800 completions (**50.5%**).

---

## 4. The model

### Why Delhi NCR
- **Student density.** 12.35 lakh students enrolled in higher education in Delhi alone (AISHE 2023-24) —
  the densest college market in India, before counting Noida, Greater Noida, Gurugram, Ghaziabad and
  Faridabad.
- **Campus clustering.** 100+ campuses within a ~25 km radius is what makes the college-partnership
  channel — our cheapest and highest-converting — a repeatable motion rather than 60 bespoke deals.
- **Transit.** 303 Metro stations, 64.6 lakh daily journeys, 99.95% punctuality. Our largest leak is
  day-of no-shows, and travel friction is the lever on it. A sprawling, car-dependent market would make
  the single most valuable bet (the show-up engine) much weaker.

### Structure
The model is per-channel, not top-down. For each channel:

```
identified   = spend / CPL,  CPL = CPL_2025 × (spend multiple)^α     [capped at a supply ceiling]
registered   = identified × (id→reg_2025   + uplift)                 [ceiling 93%]
confirmed    = registered × (reg→conf_2025 + uplift)                 [ceiling 96%]
attended     = confirmed  × (conf→att_2025 + uplift)                 [ceiling 92%]
```

**Saturation exponent α** — evidence-set, not guessed. Paid Social's CTR decay under accumulating spend
versus College Partnerships' rising CTR is the basis for the split:

| Channel group | α | Rationale |
|---|---:|---|
| College Partnerships | 0.18 | CTR still rising at 2025 spend; constrained by partner headcount, not audience |
| Referrals | 0.20 | scales off the registered base |
| Ambassadors, Community | 0.22 | constrained by recruitable reps / finite groups |
| Paid Social, Creators | 0.45 | measured CTR decay 2.72% → 1.33% |
| Organic Search | 0.55 | you cannot buy search demand |

**Supply ceilings** (assumption): 60 partner college clubs × ~70 identified = 4,200; 200 ambassadors × ~22
= 4,400; referrals at ~0.30 identified per registrant = 3,300; organic capped at ~3.1× 2025 = 900.

**Conversion uplifts** from the bets — base is deliberately conservative:

| | id→reg | reg→conf | conf→att |
|---|---:|---:|---:|
| Base | +3.0pp | +1.5pp | +5.0pp |
| Stretch | +7.0pp | +3.5pp | +11.0pp |

**Walk-ins.** 2025 produced 125 with no effort — 6.5% of attributed attendance. Base holds that rate at
scale (500). Stretch doubles it with bet B5 (1,000).

### Budget allocation

| Channel | 2025 | 2026-27 plan | Change |
|---|---:|---:|---|
| College Partnerships | 11% (₹31k) | **28%** (₹2.52L) | scale |
| Campus Ambassadors | 15% (₹42k) | **23%** (₹2.07L) | scale, restructured |
| Student Referrals | 7% (₹19k) | **18%** (₹1.62L) | scale |
| Community Groups | 6% (₹16k) | 12% (₹1.08L) | hold |
| Paid Social | **34%** (₹93k) | **9%** (₹81k) | cut — absolute, not just share |
| Organic Search | 5% (₹14k) | 5% (₹45k) | demand-capped |
| Creator Partners | **22%** (₹59k) | **5%** (₹45k) | cut, performance-only |

Paid Social falls from ₹93,000 to ₹81,000 in absolute rupees **while the total budget triples**.

### Output

| | Base | Stretch |
|---|---:|---:|
| Identified people | 10,557 | 11,057 |
| Registered | 8,800 | 9,076 |
| Confirmed | 8,179 | 8,594 |
| Walk-ins | 500 | 1,000 |
| **Verified attendees** | **7,671** | **8,710** |
| Blended CPA | ₹117 | ₹103 |
| vs 2025 | 3.74× | 4.25× |

### Capacity — the real ceiling
10 gate lanes × 240 scans/hr × 10 operating hours, with a 9,000/day safe-occupancy cap. Applying the 2025
both-day rate of 35.4%: `9,000 × 2 ÷ 1.354 = 13,297` unique visitors. The stretch target sits 34% below
this, and projected peak gate load (1,651/hr) sits below the 2,400/hr throughput. The plan is not
modelling past the physical wall, and the dashboard raises an alert if a projection ever crosses it.

---

## 5. Prioritisation framework

**Evidence × Impact ÷ Effort.** A standard ICE score, with *Confidence* replaced by **Evidence**: how
strongly the 2025 source pack supports the *mechanism*, not just the outcome. A bet only outranks another
if the data already separates them. This is why the show-up engine (B2) — which has no audience of its
own and a modest headline contribution — ranks above two larger channel bets: it has the strongest
evidence (a measured +12.8pp differential), it multiplies every other bet, and its marginal cost per
incremental attendee is near zero because the audience is already acquired.

| # | Bet | Evidence | Impact | Effort | Contribution | Budget |
|---|---|---|---|---|---:|---:|
| 1 | College Partnership Engine | ₹81 CPA, 91.7% show-up, unsaturated | high | medium | 2,290 | ₹2.52L |
| 2 | Show-up Engine | +12.8pp / +11.4pp measured differentials | medium | low | +477 † | ₹0.60L |
| 3 | Referral Flywheel | ₹69 CPA, 85.9% show-up, on 7% of budget | high | medium | 1,837 | ₹1.62L |
| 4 | Ambassadors on Output Pay | highest volume, worst show-up of the relationship channels | medium | high | 1,707 | ₹2.07L |
| 5 | Gate-side & Last-mile | 125 free walk-ins, 18:00 spike of 400/hr | low | low | +499 | ₹0.30L |

† B2 raises confirmed→attended across every channel, so its contribution is already inside the channel
numbers above and is **not** added again. Reconciliation: 2,290 + 1,837 + 1,707 + 1,876 (four retained
minor channels) = 7,710 attributed, + 1,000 walk-ins = **8,710**.

Contributions are computed leave-one-out against the stretch case in `scripts/model.py`, which is why they
reconcile exactly rather than being asserted.

### Deprioritised, with the reason
- **Cold paid social at scale** — ₹274 CPA, 58.6% show-up, CTR decaying under its own spend. Retained only
  for retargeting and lookalikes built on *attendees*, not clickers.
- **Flat-fee creator deals** — ₹337 CPA, the worst in the set. Retained at 5% on pay-per-verified-check-in,
  which transfers delivery risk to the creator.
- **The nurture email sequence** — killed outright. 0.3pp of measured lift is not a programme.
- **Buying more search** — cheap but demand-capped; only 290 people found the fest this way.
- **A bigger headline act** — nothing in the data supports it, it concentrates risk in one night, and the
  18:00 spike suggests it produces a surge rather than two-day attendance (day 2 fell 1,430 → 1,345).

---

## 6. The product — Growth Center

### What it does
- **Measure** — full funnel from identification to verified admission, per channel, against the plan's own
  ramp curve. Budget burn, CPL, CPA, pace index, projected funnel and projected attendance.
- **Diagnose** — threshold rules fire without being asked: behind pace, burning faster than delivering, a
  bet under its stop floor, allocation drifting from the approved budget, overdue tasks, a projection over
  venue capacity.
- **Decide** — a reallocation simulator re-prices remaining spend at each channel's own *observed* CPL,
  inflated by that channel's saturation exponent when pushed past plan, and returns the attendee and CPA
  delta before anything is committed.
- **Execute** — tasks with owner, due date, priority, linked campaign and linked bet. Create, reassign,
  advance, delete. Experiment readings are editable and feed straight back into the projection.
- **Answer** — an embedded AI growth analyst (below).

Everything is recomputed from scratch on every change. Editing a campaign budget, this week's actuals or an
experiment reading moves the funnel, the projection, the alerts and the copilot's answers together.

### Projection model used by the product
```
remaining       = max(0, planned_budget − spend_to_date)        (zero if paused/stopped)
forward CPL     = observed CPL × (planned_budget / original_plan)^α
projected ident = identified_to_date + remaining / forward CPL
projected reg   = projected ident × observed id→reg   (falls back to the plan rate on thin volume)
projected conf  = projected reg   × observed reg→conf
projected att   = projected conf  × (plan conf→att + (B2 reading − 5.0pp))
walk-ins        = 6.5% of attributed attendance, or scaled by the B5 reading once it exists
```
Confirmed→attended is the one rate that cannot be observed before the gate opens. It is projected from the
2025 rate and moved **only** by the measured B2 holdout delta, and it is labelled a projection everywhere
it appears.

### The AI copilot
Not a wrapper around a prompt. The model receives **no figures** in its context. It answers by calling ten
tools that read the same live state the dashboard renders:

| Tool | Returns |
|---|---|
| `get_summary` | targets, budget, pace, projected funnel, capacity, open alerts |
| `get_campaigns` | every campaign with burn, pace, CPL, projection, and its 2025 comparison |
| `get_campaign_weekly` | week-by-week actuals for one campaign |
| `get_funnel` | 2026-27 stages, the 2025 leak waterfall, per-channel conversion |
| `get_experiments` | bets, hypotheses, 2025 evidence, readings, thresholds, verdicts |
| `get_tasks` | filterable by status, owner, overdue |
| `get_2025_baseline` | corrected actuals, data-quality corrections, gain decomposition |
| `simulate_reallocation` | attendee and CPA delta of a budget move — **non-destructive** |
| `create_task` | **stages** a task; the user must click Confirm before it is written |
| `update_task_status` | advances a task |

The system prompt requires it to call tools before answering, to separate **evidence** (2025 actuals,
campaign-to-date actuals) from **assumption** (projections, plan rates, simulated data), to show its
arithmetic, and to say plainly when the workspace does not hold what was asked — it is given an explicit
list of things the data does not cover (social engagement rates, ticket revenue, sponsor data, competitor
festivals, anything after the event date).

Worth testing:
- *"Where are we behind, and what should I do this week?"* — multi-tool diagnosis with a ranked action list
- *"What if I move ₹20,000 from Paid Social to College Partnerships?"* — returns a real delta; asking to
  move more than is uncommitted returns a refusal naming the actual headroom
- *"Why did only 2,050 people attend in 2025?"* — should give the corrected figure and the dedupe reasoning
- *"What is our Instagram engagement rate?"* — should decline rather than invent
- Edit a budget or an experiment reading on the dashboard, then ask again — the answer changes

### Persistence
Edits survive a reload. In the Claude artifact the state is written to the artifact database (shared across
viewers); deployed anywhere else it is written to `localStorage` (per browser). The page detects which is
available and says so in the sidebar. "Reset demo data" restores the seed.

---

## 7. Running it

### Option A — the hosted artifact (zero setup)
Open the link. Persistence and the AI copilot both work with no configuration. **Requires a claude.ai
sign-in**, so for an evaluator without one, use Option B.

### Option B — deploy to Vercel (recommended for sharing)
```
project/
├── index.html
└── api/
    └── chat.js
```
1. Drag the folder into Vercel (or `vercel deploy`). No build step, no framework.
2. Add an environment variable **`GEMINI_API_KEY`** — a free key from
   <https://aistudio.google.com/apikey>.
3. Redeploy. The page probes `/api/chat` on load, finds the proxy, and the copilot is live for every
   visitor with the key never leaving the server.

### Option C — any static host, or open `index.html` directly
Everything except the copilot works immediately. The copilot shows a panel to paste a Google AI Studio
key, which is stored in that browser only and sent straight to Google.

---

## 8. Tools used

| Tool | Used for | Plan |
|---|---|---|
| Python 3 (pandas, openpyxl) | reading the source pack, the funnel correction, the growth model, seed generation | free / OSS |
| Vanilla HTML + CSS + JavaScript | the entire product — no framework, no build step, one file | free |
| Hand-written SVG | every chart in the product and the deck | free |
| Claude artifact runtime (`db`, `sample`, `user`, `downloads`) | hosted persistence and the copilot's model access | Claude plan |
| Google Gemini (`gemini-2.5-flash`) + Vercel functions | the copilot when deployed outside Claude | free tier |
| Chrome headless | HTML → PDF for the deck | free |
| jsdom | the headless test suite | free / OSS |

**Written from scratch**, not reused: the funnel correction, the growth model, the product, the charts, the
copilot tool layer, the deck. **Verified**: the categorical palette was validated programmatically for
colour-blind separation, lightness band, chroma floor and contrast rather than chosen by eye; the model's
arithmetic reconciles across the deck, the product and this README because all three read the same
generated `model.json`.

### Tests
`scripts/test_app.js` boots the product in jsdom and asserts: no runtime errors, all six views render,
every copilot tool returns valid output, `simulate_reallocation` leaves state untouched and moves in the
right direction, and a budget edit propagates to the projection. `scripts/test_gemini.js` mocks the Gemini
endpoint and asserts the full tool-calling loop — system instruction placement, tool declarations, the
`functionResponse` round-trip, and rendering.

---

## 9. Known limitations

1. **The 2026-27 campaign data is simulated.** Only the 2025 figures are real. The product labels this and
   the copilot is instructed to distinguish them, but no amount of labelling makes simulated data evidence.
2. **Confirmed→attended cannot be validated before the event.** It is the single most important rate in the
   model and the one with the least support. The B2 holdout exists precisely to put a real number on it by
   T-21 days.
3. **Saturation exponents are inferred from CTR decay, not from a spend-response curve.** The 2025 pack has
   one spend level per channel, so there is no way to fit a proper curve. If α for the relationship
   channels is really 0.35 rather than 0.20, the base case falls by roughly 1,200 attendees.
4. **Supply ceilings are assumptions.** 60 partner colleges and 200 ambassadors are plans, not signed
   agreements. This is the assumption I would test first, and slide 3 states what happens if it fails.
5. **Attribution is first-touch, as the source pack supplies it.** The field guide warns that alternative
   attribution definitions must be explained; a multi-touch model would likely move credit from referrals
   and organic back toward paid social, which first touched many of those people. The reallocation argument
   rests on conf→att and CPA, which are attribution-independent at the channel level, but the identified
   counts are not.
6. **Light mode only.** No dark theme; the palette was validated against the light surface only.
7. **No authentication or roles.** Anyone who can open the page can edit it. Real deployment would need
   per-user permissions, an audit trail on edits, and a proper database rather than a document store.
8. **The copilot can be slow on multi-tool questions** (several sequential model round-trips) and has no
   streaming in the Gemini path. It also cannot write to campaigns — only tasks — by design.
9. **Delhi NCR audience sizes beyond the AISHE figure are estimates**, not survey data.

---

## 10. File map

```
CampusFest-Growth-Strategy-Trishant.pdf   the three slides
index.html                                 the Growth Center (single file, no build)
api/chat.js                                Vercel serverless proxy for Gemini
README.md                                  this file
analysis/
  funnel.py        source-pack correction and the per-channel funnel
  deep.py          leak analysis, saturation evidence, show-up differentials
  model.py         the growth model, decomposition and per-bet contributions
  seed.py          generates the product's seed dataset
  deck.py          generates the deck HTML
  test_app.js      headless product tests
  test_gemini.js   AI tool-loop tests
  model.json       the model output every deliverable reads
```
