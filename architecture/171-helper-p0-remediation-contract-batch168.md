# 171 — Helper P0 Remediation Contract: Crosstab, Shannon & Vote Allocation (Batch 168)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 168 — high-risk helper correctness/resource remediation design  
**Document ID:** MINDLOOM-HELPER-P0-REMEDIATION-171  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — proposed contract and fixtures; no code/test changed  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parents:** architecture/164, 165, 170  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No handler, schema, tests, benchmark, merge or deployment changed.

---

## 0. Decision

Three helper areas should be remediated before they are routed to learners:
1. sociology.categorical_crosstab — output cardinality must be bounded before dense matrix allocation;
2. sociology.shannon_diversity — normalized category collisions must never silently overwrite counts;
3. political_science.dhondt_seat_allocation and largest_remainder_allocation — integer size, tie policy and output serialization must be explicit.

These fixes are small and local. Do not redesign all 31 helpers or create a new dependency for them.

---

## 1. categorical_crosstab — bounded output contract

### 1.1 Current failure shape

Current input limit is 10,000 records. Row and column category cardinalities are unconstrained except by record count. The implementation builds every row × every column cell, including zero cells.

Worst case:
- 10,000 distinct row categories;
- 10,000 distinct column categories;
- 100,000,000 dense cells;
- another percentage entry per cell.

This can exhaust memory or produce an enormous response even though the record count is within the declared input limit.

### 1.2 Required preflight

Keep the initial record limit, but after collecting unique categories and before building the dense result:
- row_category_count = number of unique normalized row labels;
- column_category_count = number of unique normalized column labels;
- projected_cells = row_category_count × column_category_count;
- reject if any configured category/cell limit is exceeded.

The exact limits must be chosen by measured p95 response size and peak RSS. Do not invent a high limit from the 10,000-record input bound.

Candidate policy for a first safe pilot:
- separate max_rows and max_columns;
- a strict max_dense_cells;
- reject with a stable crosstab_cardinality_limit_exceeded error;
- include only safe metadata (counts/limits), not partial giant output.

Alternative:
- sparse representation that returns only nonzero cells;
- still cap row categories, column categories, nonzero cells and output bytes;
- UI must render missing cells as zero if that is the selected contract.

Do not silently truncate categories or cells; that changes statistical meaning.

### 1.3 Test vectors

- C01: 2×2 categories — expected full dense table.
- C02: one row category, 10 columns — accepted within policy.
- C03: 10 rows, one column — accepted within policy.
- C04: exactly max_dense_cells — accepted.
- C05: max_dense_cells + 1 — rejected before dense allocation.
- C06: 10,000 records with 10,000 distinct row and column categories — rejected.
- C07: repeated labels with outer whitespace — normalized consistently.
- C08: empty/null category — rejected.
- C09: same row_field and column_field — rejected.
- C10: output JSON bytes at maximum accepted category count — within response cap.

The test should instrument or isolate matrix construction to prove C06 is rejected before the cell dictionary is built.

---

## 2. shannon_diversity — normalized-key correctness

### 2.1 Current defect

The current code strips category labels and assigns:
clean[label] = raw_count

If two raw keys normalize to the same label, the later value overwrites the earlier count.

Example:
- "A": 2
- " A ": 3

Both normalize to "A", but current result keeps 3 rather than 5.

This changes total observations, proportions, entropy and effective category count.

### 2.2 Owner decision: reject or aggregate

Two valid contracts are possible:

**Option A — reject collisions**
- Normalize labels using a documented policy (at minimum trim surrounding whitespace).
- If a second raw label maps to an existing normalized label, return normalized_category_collision.
- Safest when distinct labels must remain distinct.

**Option B — aggregate collisions**
- Normalize labels using the documented policy.
- Add counts into clean[label] rather than overwrite.
- Return the normalized category map and aggregated count.
- This treats whitespace-only variants as the same category.

Do not silently overwrite.

Case folding and Unicode normalization are separate policy decisions. Do not merge "A" and "a" unless the contract explicitly says category labels are case-insensitive. Apply NFC/NFKC only after domain review.

### 2.3 Numeric bounds

- Counts must remain nonnegative integers, not bool.
- Set a maximum digit count or explicit count maximum.
- Set a maximum total count.
- Ensure proportions are computed without overflow/precision collapse.
- Return exact count totals as strings if they can exceed interoperable JSON integer range.
- Keep entropy as a floating result with documented tolerance and log base (current output is nats).

### 2.4 Test vectors

- S01: {A: 2, B: 3} — entropy expected from p=(0.4,0.6).
- S02: {A: 2, " A ": 3} — reject or aggregate to A:5 per chosen policy.
- S03: {A: 2, a: 3} — remain separate unless case-folding is approved.
- S04: empty label — reject.
- S05: zero-count category — excluded from positive proportions, but input policy explicit.
- S06: all-zero counts — reject.
- S07: one positive category plus zero categories — entropy zero, effective category count one.
- S08: equal counts across k categories — entropy ln(k), effective number k.
- S09: maximum accepted count and total — exact total serialization.
- S10: huge count input — reject before float conversion if beyond contract.

Independent oracle:
- use Decimal or high-precision reference for proportions and entropy;
- test small cases against a separate implementation;
- do not call production Shannon handler as oracle.

---

## 3. Vote allocation — exact integers and explicit tie policy

### 3.1 Preserve current strengths

Both implementations use exact integer arithmetic:
- D'Hondt compares quotient fractions by cross multiplication;
- largest remainder uses divmod to derive integer quota and remainder.

Keep these exact comparisons. Do not replace them with float quotient sorting.

### 3.2 Required integer contract

Define:
- maximum parties;
- maximum seats;
- maximum vote digits or maximum vote count;
- whether vote inputs are JSON integers or exact decimal strings;
- exact output representation for totals/remainders;
- maximum response bytes.

If arbitrary-size votes are supported, accept exact decimal strings and return exact decimal strings. Do not rely on JavaScript JSON numbers for values beyond 2^53−1. If school-level limits are sufficient, use a measured numeric cap and reject larger values.

The D'Hondt inner loop performs up to seats × parties quotient comparisons. Bound both dimensions and vote digit length.

Largest remainder sums party votes; a total may contain more digits than any individual vote. Apply the bound to total and all returned exact values, not just each input field.

### 3.3 Tie policy

Current behavior uses input order as the final tie-break:
- D'Hondt only replaces the current winner when the new quotient is strictly greater;
- largest remainder sorts by descending remainder numerator, then original index.

This is deterministic but implicit. Make it explicit in output:
- tie_break_policy;
- tie_break_order/version;
- whether it is pedagogical input-order, alphabetical, or a jurisdiction-specific rule.

For real election claims, require official jurisdiction rules and tie-break source evidence. Do not present the default input-order tie break as a universal election law.

### 3.4 Output-size design

D'Hondt currently returns one allocation record per seat. At 10,000 seats this creates 10,000 event objects.

For learner use, consider returning:
- per-party final seat counts;
- optional allocation trace only when explicitly requested and under a smaller cap.

Do not remove the trace without a versioned response change; it may be useful pedagogically.

### 3.5 Test vectors

- V01: simple D'Hondt allocation with a unique winner each round.
- V02: exact quotient tie; verify declared tie policy.
- V03: same parties in a different input order; result should follow explicit policy.
- V04: largest-remainder exact equal remainders.
- V05: seats fewer than parties.
- V06: zero votes for some parties.
- V07: all votes zero — reject.
- V08: duplicate party names — reject.
- V09: bool/float/negative votes — reject.
- V10: maximum accepted vote digits and seats.
- V11: total vote digits exceed configured bound — reject before allocation.
- V12: exact output serialization for totals and remainders.
- V13: official jurisdiction tie-break fixture, if a jurisdiction-specific mode is added.

Independent oracle:
- separately implement D'Hondt using Fraction/heap or exact quotient sequence;
- separately implement largest remainder using exact rational quotas;
- compare final allocations and trace;
- test conservation: allocated seats sum to requested seats;
- test monotonicity/known paradox properties only where mathematically applicable; do not assert false universal properties.

---

## 4. Related helper semantics to correct before learner exposure

These are not necessarily bugs, but need an explicit product decision:
- financial_ratios: should gross margin below zero be allowed? It is mathematically valid.
- thermal_expansion: should signed negative coefficients be supported? Some materials exhibit negative thermal expansion.
- IRAC and argument_structure: rename structure_complete to fields_present unless a substantive rubric is run.
- chronology_audit: replace O(n²) duplicate-date counting with Counter; keep source verification separate.
- palette_contrast_audit: use a separate WCAG oracle, not only color_contrast itself.

---

## 5. Implementation sequence after approval

1. Add unit tests for normalized-key collision and crosstab cardinality.
2. Implement preflight limits before dense allocation.
3. Implement chosen Shannon collision policy and exact count limits.
4. Add vote integer bounds and explicit tie-break output.
5. Add independent oracle fixtures.
6. Add API response-size and serialization tests.
7. Measure CPU/RSS at maximum accepted input.
8. Only then expose the helpers through canonical manifest, router and validator.

No route or validator change should happen before these tests pass.

---

## 6. Non-decisions

- No exact max_dense_cells value is approved in this document.
- No Shannon collision policy (reject vs aggregate) is approved.
- No vote digit limit or tie policy is approved.
- No helper is marked oracle-verified or production-ready.
- No code or test was changed.

**Final status: IN_RESEARCH / DRAFT.** The remediation contract narrows the next work to three high-risk helper areas while preserving exact arithmetic and useful existing limitations.
