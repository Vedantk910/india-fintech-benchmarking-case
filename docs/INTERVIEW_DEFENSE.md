# Interview Defense: Formulas in Plain English + Partner/Case Q&A

Two parts. **Part 1** turns every computed line into one-sentence plain
English — so if a partner points at a number in the deck and asks "how did
you get that?", you answer in words, not code. **Part 2** is a 10-question
partner/case drill with the exact framing to use.

All values below are the live pipeline numbers from
`outputs/benchmark_metrics.json` (seed 42).

---

## Part 1 — Formulas in plain English

**Revenue (Archetype A).** "Take the total UPI/merchant transaction volume
the platform processed, multiply by a very thin net spread — a few basis
points — that's the payment-revenue. Then add the SaaS, merchant-credit and
wealth cross-sell revenue. The whole thing is only ~12 bps of volume, which
is the entire point of the case: payments alone is a low-margin utility."

**Contribution margin.** "Subtract variable costs — customer acquisition and
marketing plus credit provisions — from revenue. What's left is
contribution; divide by revenue. For the payments archetype that's ~85% in
FY26 because the only real variable costs are marketing and a small
provision line."

**Credit cost (the biggest cost line).** "For a balance-sheet lender it's
the expected credit loss — provisions — as a percentage of the book we fund.
For an asset-light platform it's the *share of credit loss we retain* when
we distribute credit to banks, and that's the line the whole strategy hinges
on."

**LTV / CAC.** "Life-time value over customer acquisition cost. We take
three years of contribution per customer, divided by what it costs to
acquire one. 7.5x means every rupee we spend to win a customer is worth
back about seven and a half times over three years — that's a healthy,
sustainable unit-economics signature. Below ~3x most boards get nervous."

**CAC payback.** "Divide the acquisition cost by the contribution a customer
makes in a year, convert to months. Four months for the payments archetype
means the marketing dollar turns over fast — that's why volume can be
compounded. The marketplace is 16 months, which is why it's still
investment-phase."

**Risk-adjusted net spread.** "The gross yield we earn, minus expected
credit loss, minus servicing cost, all in basis points. It's the *true*
economic spread after risk. NBFC ~580 bps, payments ~745 bps, marketplace
~215 bps — and that ordering is the whole competitive 2×2."

**TAM / SAM / SOM.** "TAM is every digitally-reachable, GST-active MSME.
SAM is the subset that passes underwriting *and* can be reached on a digital
channel. SOM is a deliberately modest 10% three-year share of SAM. Each pool
is firm-count × average ticket × 10⁷, so it's a bottom-up, defensible size
— not a top-down '15% of a market' hand-wave."

**SOM net contribution.** "SOM revenue, then haircut for expected credit
loss (40% of contribution) and operating cost (30%). What remains is the
*net* economic value of that credit business — ₹28.1 Cr. That's the number
to defend."

**Scenario EBITDA.** "For each scenario, MSME disbursement × net take-rate
(that's take-rate minus credit-loss-and-ops in bps) gives net credit
revenue; add wealth and SaaS revenue, subtract fixed ops. FY29E base is
₹610 Cr; bear ₹241 Cr; bull ₹1,077 Cr. The fan is the range of the
platform's value."

**Sensitivity grid.** "A two-way: take-rate down one axis, annualized credit
loss down the other, and the cell is the net contribution over the SOM pool.
It's how I'd defend the plan to a partner who says 'what if credit loss
worsens' — I point to the break-even cell, not a single point estimate."

**Margin bridge.** "Start at the payments-only baseline margin (38%), then
add the point-lifts of each cross-sell (SaaS +6, MSME co-lending +9, wealth
+5) and subtract the incremental provisions and collection ops (−4). Net:
38% to 54%."

---

## Part 2 — 10 Partner / Case Q&A

**1. "Why is payments the baseline and not the NBFC?"**
The case is *market entry* for a payments platform. The NBFC is the
benchmark that shows the ceiling of credit economics (914 bps gross) and its
cost (2,300 bps of ECL). We enter *like* the NBFC's yield but *without* its
balance-sheet and funding risk — off-balance-sheet distribution. That's the
asymmetric, defensible position.

**2. "Is 10% 3-year SOM defensible?"**
It's a deliberately conservative planning number, not a forecast. The
sensitivity grid lets us scale it. If a partner pushes the number, I
re-run SOM at 5% / 10% / 15% of SAM and show the net-contribution scaling —
it's linear, so the whole thesis survives any reasonable share.

**3. "What breaks the thesis?"**
Two things. (a) UPI MDR re-monetizing above ~10 bps — the payments layer
becomes the pool and the cross-sell logic weakens. (b) Co-lending take-rate
commoditizing below the 120 bps break-even row of the grid — credit stops
being accretive and I stay in SaaS + wealth. I'd pre-emptively surface both
as kill-criteria.

**4. "Why is the marketplace's FY26 EBITDA so low?"**
It's the shape of an asset-light aggregator: heavy marketing (33% of
revenue) and tech build-out in a growth phase, with zero credit loss. Its
value is the *compounding* of renewal trails, not current EBITDA. That's
why I use it to illustrate the payback-16-months, long-tail archetype, not
to argue it's unattractive — it's the cheapest capital intensity of the
three.

**5. "How do you handle the RBI's FLDG caps?"**
The roadmap is built inside them, not around them. The platform earns an
origination + servicing take-rate; the *bank* holds the credit risk via
co-lending, which is exactly what FLDG / FLDG-2025 rewards and caps the
platform's own exposure on. So the cap is a non-issue by design.

**6. "Your credit cost assumption for the platform — is it honest?"**
I retain only the platform-attributable ECL share, at 40% of contribution
in the SOM haircut, plus 30% ops. The sensitivity grid's credit-loss axis
(90–250 bps) brackets the realistic range. If actuals land at 250 bps
against a 150 bps take-rate, the cell goes negative — which is exactly the
kill-criterion: cap disbursement. I'd rather show that honest downside than
a rosy point.

**7. "Why not just buy a small NBFC?"**
Buying one imports its funding cost, its ECL book and its balance-sheet
risk — the two cost lines that make the NBFC's margin only ~19%. The
distribute-on-co-lending model captures the *yield* without the *risk*. If a
partner wants the balance-sheet optionality, that's a separate M&A thesis,
not this market-entry one.

**8. "What's the single most important number to get right?"**
Digital-channel penetration (25% of credit-eligible firms reachable
digitally). It's the multiplier that turns a large but static underwriting
pool into a serviceable SAM. If that's really 15%, the SAM and every
downstream SOM scales down ~40%. I'd validate it with the bank's own
underwriting data before committing capital.

**9. "Bear case ₹241 Cr FY29E — is that a floor?"**
It's the modeled bear: disbursement 58% of base, take-rate 100 bps, credit
loss 55 bps. It's still positive and still funds the platform at the 38%
baseline margin. The floor is "stay in payments + SaaS + wealth and run
zero new credit" — which is the 38% baseline, not zero. The downside is
bounded, and that's the strategic point.

**10. "Walk me through how you'd sequence and gate the three horizons."**
H1 (0–6m): retention and SaaS, deepen GST + repayment data. **Gate:**
retention and repeat-rate hit threshold, else no H2 launch. H2 (6–18m):
cash-flow underwritten working-capital credit to the top merchants.
**Gate:** ECL under 40% of contribution and pass-rate above the 35% model
assumption, else cap disbursement at one-third of plan per year. H3
(18–36m): bank co-lending at scale plus wealth trail. **Gate:** co-lending
take-rate above the 120 bps grid break-even, else stay asset-light on
wealth only. Each gate is a number from the model, so the sequence is
self-policeing.

---

### Defense posture

Every answer above does three things: (1) restates the question so the
partner knows I heard it, (2) answers with a **number from the model**,
never a vibe, and (3) names the **condition that would change my answer**.
That last one — surfacing the falsifier unprompted — is what separates a
"good" case answer from a "hire" case answer.
