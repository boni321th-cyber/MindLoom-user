# D-01 G1 Test Fixture Inventory, Deterministic Payload Goldens and Test-Data/Oracle Separation — Batch 459

**Document ID:** MINDLOOM-ARCH-464  
**Research batch:** 459  
**Status:** IN_RESEARCH / DRAFT — source-verified fixture specification; no fixture files, tests or source changes created/executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–463  
**Decision:** G1 remains READY FOR OWNER REVIEW; implementation and test changes remain NOT AUTHORIZED

---

## 1. Executive result

This batch creates a minimal, source-aligned four-step lesson golden for G1 normalization and generation integration. It is a deterministic contract fixture, not a fake engine result, learner dataset, production lesson or independent mathematical oracle.

The source audit found a three-way sequence contract mismatch:

| Source | Exact contract |
|---|---|
| Base AIEngine prompt | Exactly 1 ordered board unit per step |
| Correction prompt | 1–3 sequence units per step |
| AIEngine._normalize | 1–4 sequence units per step |

The canonical fixture therefore uses exactly one unit per step. Separate normalizer boundary cases exercise two, three and four units. This prevents the main test golden from passing while violating the model's base prompt.

The canonical lesson contains:
- exactly four advanced-level steps;
- one graph draw using expression x**2;
- one math draw;
- two text draws;
- one sequence unit per step;
- no graph coordinates or sampled points;
- no source quote, learner data, authorization field or model-owned status metadata.

The canonical compact-JSON SHA-256 is recorded below. It is an integrity digest for the fixture bytes, not proof that the lesson is mathematically correct.

## 2. Pinned source evidence

| Source | Blob SHA | Lines | Verified contract |
|---|---|---:|---|
| src/ai_engine.py | 70a6e7adb727831abadb1bfc74843815a259e15f | 456–462 | Base OUTPUT CONTRACT; one sequence unit per step |
| src/ai_engine.py | same | 504–566 | Normalizer step/draw/sequence rules |
| src/ai_engine.py | same | 688–780 | Generation, correction retry and attempt states |
| src/engines/graph_spec.py | 7c322402c12a6594478deed1413ca51a67626f49 | 1–35 | Top-level NumPy/SymPy imports and bounded _clean expression syntax |
| tests/test_teaching_sequence_contract.py | 8b94e43af058427c90eee6b918d8861516a0585c | 8–46 | Existing sequence fixture and positive/negative tests |
| tests/test_lesson_graph_normalization_safety.py | ec259c60cec9eca83d146ad358d742d26296c3f8 | 8–54 | Existing graph fixture and axis-bound cases |

### 2.1 Prompt and normalizer mismatch

Base prompt at src/ai_engine.py lines 456–462 says:
- every step has exactly one say, one draw and one sequence;
- sequence has exactly one ordered board unit per step;
- the write value equals draw.content after whitespace normalization.

Correction prompt at lines 750–752 says 1–3 sequence units. The normalizer at lines 504 onward accepts a list of length 1–4.

This discrepancy is now explicitly corrected in the Batch 456 and Batch 457 research documents. The canonical fixture does not use the broader normalizer allowance.

### 2.2 Graph expression cleaner boundary

The pinned graph_spec module imports NumPy and SymPy at module import time. Its _clean function:
- stringifies the supplied expression;
- normalizes selected operator glyphs;
- strips the left side of an equals sign;
- rejects empty expressions and expressions longer than 80 characters;
- allows only a bounded set of characters and function names;
- limits numeric token length;
- restricts exponent syntax;
- returns a cleaned expression string or None.

For the fixture, x**2 is within the literal grammar and has a one-digit integer exponent. The test may call the exact cleaner in a dependency-enabled diagnostic to establish that the expression is accepted. That is only syntax admissibility; it is not graph correctness or a computed graph result.

Because graph_spec imports NumPy and SymPy at module import, a root-only environment may leave AIEngine._clean_expr unavailable. G1 must still deny graph by default when that validator is unavailable. Do not interpret the missing validator as permission.

## 3. Canonical lesson golden

**Fixture ID:** G1-ADV-GRAPH-01  
**Fixture version:** 1  
**Use:** valid advanced model response for real AIEngine.generate_lesson and real _normalize tests  
**Request context:** subject=math, voice_lang=English, level=advanced, intent=explain, reference="", engine_context=""  
**Expected prompt step count:** 4  
**Sequence units per step:** exactly 1

~~~json
{
  "title": "Understanding a Quadratic Curve",
  "steps": [
    {
      "say": "First, we examine why this curve rises on both sides.",
      "draw": {
        "type": "graph",
        "expression": "x**2",
        "xmin": -5,
        "xmax": 5,
        "content": "y = x²"
      },
      "sequence": [
        {
          "write": "y = x²",
          "pronounce": "why equals x squared",
          "explain": "This board label names the function we will study."
        }
      ],
      "kind": "why"
    },
    {
      "say": "Next, notice how the squared term shapes this curve.",
      "draw": {
        "type": "math",
        "content": "x² + 2x + 1"
      },
      "sequence": [
        {
          "write": "x² + 2x + 1",
          "pronounce": "x squared plus two x plus one",
          "explain": "Each term contributes to the expression's value."
        }
      ],
      "kind": "idea"
    },
    {
      "say": "Now, compare points equally far from the vertical axis.",
      "draw": {
        "type": "text",
        "content": "The curve is symmetric about the vertical axis."
      },
      "sequence": [
        {
          "write": "The curve is symmetric about the vertical axis.",
          "pronounce": "The curve has matching sides.",
          "explain": "Equal distances from the axis give equal heights."
        }
      ],
      "kind": "example"
    },
    {
      "say": "Finally, predict the height when the input is three.",
      "draw": {
        "type": "text",
        "content": "Practice: describe the curve when the input is three."
      },
      "sequence": [
        {
          "write": "Practice: describe the curve when the input is three.",
          "pronounce": "Describe the curve at input three.",
          "explain": "Use the curve's shape to justify your prediction."
        }
      ],
      "kind": "practice"
    }
  ]
}
~~~

### 3.1 Golden digest

Canonicalization for this digest is deliberately simple and fully specified:
- Python 3.12 json.dumps;
- sort_keys=True;
- ensure_ascii=False;
- separators=(",", ":");
- allow_nan=False;
- UTF-8 encoding;
- SHA-256 over the compact canonical JSON bytes.

Canonical byte length: 1,313

SHA-256: 7bc9f963fd23cd3f531aed157835a244163911b8f4f176395bf5a8b048a66475

This digest must be recomputed from the literal fixture before any future test execution. A mismatch is a fixture-integrity failure, not a reason to update the expected digest without review.

The digest covers the lesson JSON only, not the request context, expected normalized output or test assertions. Those are separate records and should have separate identifiers if later serialized.

## 4. Fixture contract validation

### 4.1 Step and speech constraints

| Step | Kind | say words | pronounce words | explain words | Board type |
|---:|---|---:|---:|---:|---|
| 1 | why | 10 | 4 | 10 | graph |
| 2 | idea | 9 | 7 | 7 | math |
| 3 | example | 10 | 5 | 8 | text |
| 4 | practice | 9 | 6 | 9 | text |

The speech fields contain no raw equation operators or LaTeX. The board write fields retain the exact board notation. The test should still call the actual _contains_raw_math_notation and _normalize paths; the word counts above are a manual fixture review, not an independent NLP metric.

### 4.2 Sequence parity

For each step:
- exactly one sequence item exists;
- sequence[0].write equals draw.content exactly in this fixture;
- therefore the normalizer's whitespace-normalized concatenation rule is satisfied;
- write length is below 120 characters;
- pronounce length is below 240 characters;
- explain length is below 360 characters.

### 4.3 Normalizer expected outputs

For G1 public API generation with allow_graph_draw=False:
- step 1 draw becomes exactly {type: "text", content: "y = x²"};
- step 1 sequence remains unchanged;
- step 2 remains math;
- steps 3 and 4 remain text;
- four valid steps survive;
- no graph expression or axis fields survive in normalized step 1.

For an explicitly authorized internal normalizer diagnostic only:
- step 1 remains graph if the validator is callable and accepts x**2;
- xmin/xmax remain finite and ordered;
- no graph coordinates are produced by the fixture or normalizer.

The explicit-authorization diagnostic is not a public API permission and must not be wired to request fields, environment variables, cached mutable state or model metadata.

## 5. Deterministic invalid variants

Do not store several full copies of the same 1,313-byte fixture. Define invalid variants as named, single-purpose transformations over the canonical fixture, and compute the transformed payload in memory during a future approved test.

| Variant ID | Transformation | Expected behavior | Purpose |
|---|---|---|---|
| G1-ADV-GRAPH-01-SEQ-02 | In step 2, change sequence[0].write to "x² + 2x + 2" while draw.content remains unchanged; in step 3, change sequence[0].write to a different valid-length string | Two steps are discarded; only two survive; _normalize returns None | GEN invalid-sequence first response |
| G1-ADV-GRAPH-01-JSON-01 | Truncate JSON after the opening steps array | _parse_json returns None | GEN invalid-JSON retry |
| G1-ADV-GRAPH-01-JSON-02 | Use a valid JSON object with steps set to a string | parsed JSON but invalid lesson; correction retry | Distinguish parse failure from schema failure |
| G1-ADV-GRAPH-01-TRUNC-01 | Valid response body but finish_reason="length" | Current model attempt stops after one call; next model may be tried | Truncation path |
| G1-ADV-GRAPH-01-META-01 | Add model-controlled visual_status and graph_capability fields at top level | Normalizer output drops unrecognized top-level fields; API attaches its own status only after successful generation | Metadata spoofing |
| G1-ADV-GRAPH-01-EXPR-01 | Change expression to a non-string object | Graph draw downgraded; no coercion to accepted graph expression | Malformed expression type |

The invalid sequence variant deliberately changes two steps because a single bad step would leave three valid steps, and the current normalizer accepts a lesson with three surviving steps. The expected failure must be derived from the exact normalizer minimum, not from an assumption that any malformed step rejects the whole lesson.

## 6. Fixture and oracle separation

The fixture is input data. It must not contain its own expected output or a self-asserted correctness status.

Keep four artifacts logically separate:

1. **Input golden:** exact lesson response JSON and request context.
2. **Expected normalization oracle:** test-owned literal for the expected text/math/graph draw types and preserved sequence fields.
3. **Provider call oracle:** expected model, prompt, token budget, reasoning options, finish_reason and call count.
4. **API/persistence oracle:** expected route/plan/diagnostic/status and captured PostgREST body.

Never calculate expected output by calling the same normalizer under test. Never derive expected plan capabilities by calling TaskPlanner in the assertion helper. Never use the fake model's graph metadata as evidence of authorization.

The golden digest only proves that the test input has not drifted. It does not prove:
- that the teaching content is pedagogically optimal;
- that the mathematical statements were independently evaluated;
- that the graph renderer can render the expression;
- that the graph engine was executed;
- that the learner understood the lesson.

Those are separate evaluation programmes and remain outside G1.

## 7. Fixture ownership, immutability and cleanup

- One canonical inline fixture is the source of truth; no duplicate fixture file is required.
- The fixture is immutable during each test. Build a deep copy before applying a named mutation.
- Do not mutate the module-level golden in place.
- The response queue must be local to one sequential generation test. Concurrent tests use a request-keyed, lock-protected response map.
- Do not include API keys, user IDs, session IDs, source documents, real learner answers or private content.
- No external source quotation is included; reference is explicitly empty.
- No graph coordinates, points, image, SVG, sampled arrays or fake EngineRegistry result are included.
- The graph expression is only a syntactic test input. It is not a generated graph result.
- All patches to _clean_expr, _normalize, load_reference, model budgets, API factories and rate limiting must be restored in finally/context-manager cleanup.
- No fixture file is created in this research batch.

## 8. Test-data inventory and minimality

| Data item | Needed? | Reason |
|---|---:|---|
| Four-step valid lesson | yes | Exact advanced prompt minimum |
| One graph draw | yes | G1 target behavior |
| One math draw | yes | Preserve non-graph math |
| Text draws | yes | Preserve non-graph text |
| One sequence unit per step | yes | Matches base prompt exactly |
| Four-unit sequence fixture | separate boundary only | Normalizer upper bound |
| Graph coordinates | no | Would fabricate graph execution |
| EngineExecution graph result | no | API must not execute graph in G1 |
| Real textbook source quote | no | reference is empty; no grounding claim |
| User/session identifier | no | no real persistence identity |
| Provider response fixture | yes | Deterministic generation and retry tests |
| Provider exception fixture | yes | Failure classification without network |
| Route fixture | yes | API integration, separately defined in Batch 458 |
| Persistence capture | yes for API-010 | Independent save boundary oracle |

Minimality rule: every field must be justified by a prompt, normalizer, route, persistence or assertion requirement. Remove fields that do not influence the behavior under test.

## 9. Risks and source corrections

1. The base prompt's exact-one-unit instruction was not accurately represented in the initial Batch 456/457 summaries. The source text at line 461 is authoritative; the canonical fixture now uses exactly one.
2. The correction prompt's 1–3 instruction and normalizer's 1–4 range remain inconsistent. The test design does not silently change source behavior.
3. The graph cleaner imports NumPy and SymPy at module import; the root-only environment may not load it. G1 default-deny must work independently of those packages.
4. _clean accepts expression syntax only. It does not evaluate a function, sample points or prove a plotted result.
5. The four-step fixture is a contract fixture, not a benchmark for model quality. Model output quality requires separate learner/domain evaluation.
6. The digest algorithm is Python JSON serialization, not RFC 8785 JCS. Do not label it a JCS digest.
7. A source or fixture change requires a new reviewed digest; never rewrite the expected digest to make a failing test pass.

## 10. Next research batch

**Next Batch 460 — D-01 G1 Test Harness Architecture, Patch Topology and Fixture Execution Order.**

- Define a deterministic per-test patch topology for AIEngine, QuestionRouter, planner/orchestrator, registry, API factories, rate limiter and persistence.
- Specify execution order for normalizer, generation, API, concurrency and persistence cases so global patches cannot leak.
- Define cache reset and cleanup guarantees for success, assertion failure and timeout.
- Verify the exact test module imports and unittest discovery shape without executing tests.
- Documentation-only; no source, tests, fixture files, dependencies, CI or deployment changes.
