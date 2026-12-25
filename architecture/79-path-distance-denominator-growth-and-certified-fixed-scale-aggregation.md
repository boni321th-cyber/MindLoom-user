# 79 — Path-Distance Denominator Growth & Certified Fixed-Scale Aggregation

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 76 — bounded aggregation for path distance across reversals  
**Document ID:** MINDLOOM-PATH-DISTANCE-AGGREGATION-079  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — interval aggregation method proposed; precision and output budgets pending  
**Parent documents:** 00, 40, 46, 71, 75, 76, 77, 78  
**Runtime target:** Python 3.12  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Doc 78 identified a denominator-prime exception for path distance: when a segment reverses, its turning time (	au_*=-v/a) can introduce prime factors from the acceleration numerator. Summing exact rational path distances over many such segments can produce a large common denominator.

This batch evaluates a way to avoid constructing one enormous exact Fraction for the aggregate.

**Recommended approach:**
- compute each segment's path-distance contribution exactly as a bounded rational;
- convert each nonnegative rational contribution into an outward-rounded integer interval at a shared scale S using only integer multiplication and `divmod`;
- accumulate lower and upper integer ticks;
- retain exact per-segment evidence and the aggregate certified interval;
- refine S only if the final learner display is not uniquely determined.

For each exact nonnegative term (d_i=n_i/q_i), with (q_i>0):

[
L_i=leftlfloorrac{S n_i}{q_i}ightfloor
]

[
U_i=leftlceilrac{S n_i}{q_i}ightceil
]

Then:

[
rac{sum_i L_i}{S}
le
sum_i d_i
le
rac{sum_i U_i}{S}
]

The interval width is at most (m/S), where m is the number of non-integral terms.

This gives a bounded aggregate without multiplying all segment denominators together. It is not an exact rational total; it is a certified interval backed by exact per-segment terms. The result must be labelled accordingly.

## 1. Why exact aggregate Fraction can grow

For a segment with an interior reversal:
- turning time (	au_*=-v/a);
- turning displacement (s_* = v	au_*+rac12a	au_*^2=-v^2/(2a));
- segment displacement (Delta x);
- path distance (D_i=|s_*|+|Delta x-s_*|).

The denominator of (s_*) may contain prime factors from the numerator of a. Different segments can have different acceleration numerators. Across many segments, these denominator factors may be pairwise coprime.

Summing all exact (D_i) as one Fraction may require a denominator containing the product/LCM of many distinct factors. That can grow linearly with segment count in bit length even when each individual segment term is small.

This is a genuine different resource profile from nominal displacement, whose denominator remains 2/3/5-smooth under doc 78's preconditions.

## 2. Exact per-segment path-distance term

For each segment:
1. compute the exact end velocity and displacement;
2. determine whether an interior reversal exists using exact signs;
3. if no reversal, set (D_i=|Delta x_i|);
4. if reversal exists, compute exact turning displacement and (D_i=|s_*|+|Delta x_i-s_*|);
5. reduce the segment term to a bounded rational (n_i/q_i), with (q_i>0);
6. verify (D_ige|Delta x_i|).

The local term must pass its own numerator/denominator bit budget before aggregation.

Do not replace the path distance with absolute net displacement. That is wrong after reversal.

## 3. Fixed-scale outward enclosure

Choose a positive integer scale S. For a nonnegative exact rational (d_i=n_i/q_i):

[
z_i=S n_i
]

[
L_i=operatorname{divmod}(z_i,q_i).quotient
]

[
U_i=
egin{cases}
L_i & 	ext{if remainder}=0\
L_i+1 & 	ext{otherwise}
end{cases}
]

Then:

[
L_i/Sle d_ile U_i/S
]

Accumulate integers only:

[
L=sum_{i=1}^m L_i,quad U=sum_{i=1}^m U_i
]

Therefore:

[
L/Sle D_{total}le U/S
]

and:

[
0le U-Lle m
]

The last bound follows because each term contributes either zero width (exactly representable at scale S) or one tick.

This is an exact outward enclosure. No binary floating-point rounding is involved.

### 3.1 Signed interval terms

The same floor/ceiling method can enclose signed rational terms if the denominator is positive and the integer division semantics are explicitly floor-based.

For path distance, all terms are nonnegative, so the simpler monotone form applies.

### 3.2 Scale selection

S may be:
- a power of ten for decimal display;
- a power of two for binary interval work;
- another approved integer scale.

The scale is a resource input:
- preflight bit length of S;
- preflight multiplication (S n_i);
- cap the number of refinements;
- cap the total precision requested;
- do not accept unbounded user-requested decimal places.

No fixed S or precision value is approved here.

## 4. Certified display rounding

To display a rounded total:
1. compute aggregate interval ([L/S,U/S]);
2. apply the approved rounding function exactly to both endpoints;
3. if both endpoints produce the same display value, that display is certified;
4. otherwise increase S within the configured budget and recompute/refine;
5. if the interval still straddles a rounding boundary at the maximum budget, return NEEDS_REVIEW rather than guessing.

The exact per-segment rational evidence remains available. The aggregate interval is the certified enclosure of their sum.

Do not label the aggregate as an exact rational if only the interval is retained.

## 5. Why interval aggregation avoids denominator multiplication

Exact Fraction summation attempts to construct:

[
sum_i n_i/q_i
]

A reduced common denominator may contain the LCM of all q_i values. If each q_i introduces distinct primes, that denominator can become large.

Fixed-scale aggregation instead computes:
- one bounded integer product per segment;
- one integer quotient/remainder;
- one addition to L and U.

The aggregate accumulator denominators are always the fixed S. The integer accumulator bit length grows with the total magnitude and segment count, approximately logarithmically in the number of similarly sized terms.

Memory for the aggregate itself is independent of the number of distinct denominator primes. Per-segment evidence and output still grow with segment count and must be bounded separately.

## 6. Error-width and precision budget

If m terms are accumulated at scale S:

[
D_{total}in[L/S,U/S]
]

[
operatorname{width}le m/S
]

To guarantee a target absolute interval width (arepsilon), it is sufficient to choose:

[
Sge m/arepsilon
]

This is a sufficient bound, not necessarily minimal. Exact terms that are already representable at scale S add no width.

If the final quantity is average speed (D_{total}/T) for exact positive duration T:
- divide both interval endpoints by T;
- preserve endpoint ordering;
- use exact rational comparisons;
- account for T's numerator/denominator bits in the output budget.

For display rounding to p decimal places, S must be selected so the final interval endpoints round identically. A static formula based only on p may be insufficient near a rounding tie; adaptive refinement is safer.

## 7. Evidence model

Candidate aggregate evidence:

| Field | Purpose |
|---|---|
| aggregation_kind | certified_fixed_scale_sum |
| segment_count | number of exact path terms |
| scale | S |
| lower_ticks | integer L |
| upper_ticks | integer U |
| lower_value | L/S |
| upper_value | U/S |
| maximum_width | m/S |
| per_segment_evidence_refs | exact term and reversal proof IDs |
| rounding_policy_id | display rule |
| refinement_count | number of scale refinements |
| budget_id | precision/bit/output budget |
| evidence_digest | digest binding segment order and terms |

The digest must bind:
- segment order;
- exact input and unit evidence;
- per-segment path-distance term;
- reversal classification;
- aggregation scale and rounding policy.

A model-generated total must never replace the server-computed interval.

## 8. Independent verification

The aggregate can be independently verified without reconstructing one giant Fraction:
- verify each segment term is exact and nonnegative;
- recompute each ((L_i,U_i)) with integer divmod;
- verify L and U equal the sum of per-term ticks;
- verify interval width ≤m/S;
- verify final rounding is identical at both endpoints;
- compare against a second implementation on bounded test cases where exact Fraction summation remains tractable.

This creates a scalable independent check for the aggregate while retaining exact per-segment evidence.

## 9. Resource accounting

Required budgets:
- maximum segment count m;
- maximum per-segment numerator/denominator bit lengths;
- maximum scale bit length;
- maximum product bit length for (S n_i);
- maximum accumulator bit length;
- maximum interval width;
- maximum refinement count;
- maximum output evidence bytes;
- concurrent path-distance jobs.

The per-term Fraction must be bounded before scale multiplication. The aggregate interval cannot compensate for an oversized per-segment calculation.

Do not silently truncate segments, skip reversal terms or substitute (|Delta x|) when a path-distance budget is exceeded.

## 10. Limits and failure cases

The method does not:
- prove a wrong per-segment model is physically valid;
- determine whether a learner meant distance or displacement;
- choose a quadratic root branch;
- remove the need for exact root classification;
- make a huge segment list safe;
- provide an exact rational total unless the exact sum is separately constructed;
- justify a fixed precision without a display policy.

If any segment term cannot be verified, the complete path-distance total is not verified.

## 11. Required adversarial acceptance matrix

Future tests must include:
- many reversal segments with pairwise-coprime acceleration numerators;
- no-reversal segments with smooth denominators;
- exact terms divisible by S;
- terms just below and above an integer tick;
- negative rational helper inputs if the generic signed aggregator is supported;
- interval width exactly m/S;
- aggregate endpoints on opposite sides of a rounding tie;
- adaptive refinement until both endpoints round identically;
- refinement budget exhaustion;
- huge numerator with small rational value;
- large segment count with bounded accumulator;
- mismatch between per-segment evidence and aggregate ticks;
- omitted segment or reordered segment digest;
- output-byte budget exhaustion.

These are test designs, not executed tests.

## 12. Architecture recommendation

For future piecewise path-distance support:
- keep each segment's exact local term;
- use certified fixed-scale interval aggregation for the total;
- retain exact per-segment evidence references;
- use adaptive scale refinement for learner display;
- never claim an exact rational aggregate unless one is actually stored and verified;
- keep path-distance and nominal displacement resource budgets separate.

This is a proposed optimization, not an implementation instruction.

## 13. Batch exit gate

This research pass:
- explains exact denominator growth for sums of reversal path terms;
- defines a certified fixed-scale interval aggregator;
- derives a deterministic width bound;
- defines evidence and resource contracts;
- preserves exact local segment evidence while avoiding a huge common denominator for the total.

It does **not** prove production readiness or approve precision/resource limits.

## 14. References

1. Python 3.12 Fraction: https://docs.python.org/3.12/library/fractions.html
2. Python 3.12 integer arithmetic and divmod: https://docs.python.org/3.12/library/stdtypes.html
3. OpenStax, displacement vs distance: https://openstax.org/books/university-physics-volume-1/pages/3-1-position-displacement-and-average-velocity
4. MindLoom docs 71, 75, 76, 77 and 78.

---

**Final status:** IN_RESEARCH / DRAFT. Certified fixed-scale path-distance aggregation proposed; no precision, segment-count or resource limits approved. No code, tests, dependencies, database, merge or deployment changed.
