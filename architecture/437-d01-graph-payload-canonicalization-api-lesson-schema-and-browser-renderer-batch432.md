# D-01 Graph Payload Canonicalization, API Lesson Schema Integration and Browser Renderer Contract — Batch 432

**Document ID:** MINDLOOM-ARCH-437  
**Research batch:** 432  
**Status:** IN_RESEARCH / DRAFT — canonical payload and UI integration specification; no implementation or tests created  
**Application source baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Documentation branch:** `docs/mindloom-architecture-plan`  
**Parent:** Documents 431–436  
**Decision:** GraphLesson v1 / Lesson v2 proposal pending owner approval

---

## 1. Executive result

The graph engine, API lesson, browser board and persisted session currently use different shapes:

- graph engine: staged `steps[]`, each with `say`, `text` and a full `graph` object;
- AI lesson normalizer: `steps[]` with `say`, `sequence` and `draw` containing type/content/expression/axis bounds;
- Next.js client: `LessonStep.draw` has only type/content/expression, and `boardMarkup` renders graph content as text;
- standalone Python LessonPlayer: consumes `step.graph` and renders JSXGraph, but is not connected to the API/Next.js request path;
- Supabase: persists only the normalized `lesson` object in `learning_sessions.lesson_content`, not the separate `engine_execution` object.

The current graph lesson builder also copies the same 240-point x/y sample arrays into every graph step. This is avoidable payload duplication and complicates the database size constraint.

**Recommended architecture:**
1. one canonical `GraphLesson v1` visual asset, with samples stored once;
2. one `Lesson v2` envelope containing graph assets plus ordered step references;
3. graph-engine geometry remains authoritative; AI may enrich narration/writing but cannot invent or mutate graph coordinates or step states;
4. API returns and persists the same complete canonical lesson;
5. the current Next.js board renders the validated numeric arrays using native SVG, without evaluating raw expressions or depending on an external CDN;
6. unsupported graph rendering becomes an explicit text-only fallback, never a false graph success.

## 2. Exact source evidence

Application source baseline: `9fc8cbb210a758fcd88481487e007f64ad81f6ac`.

| Path | Source evidence |
|---|---|
| `src/engines/graph_lesson.py` | `graph_lesson_steps` creates each step as `{say, text, graph, hold}`; its state helper copies a shared base containing xs/ys/axes/title into every step |
| `src/engines/graph_spec.py` | `build_graph` samples 240 points by default and returns xs/ys/axis bounds/feature points |
| `src/engines/output_validator.py` | graph validation expects `payload.steps` and checks each `step.graph` only when present |
| `src/ai_engine.py` | `_normalize` returns only `title` and normalized `steps`; graph draw is reduced to type/expression/content/xmin/xmax |
| `api/index.py` | response contains `lesson` and `engine_execution`; session persistence writes `lesson_content: lesson` |
| `app/page.tsx` | TypeScript LessonStep omits graph geometry; setLesson mapping rebuilds draw with type/content/expression only; boardMarkup renders graph content as `<pre>` |
| `src/engines/lesson_player.py` | standalone `generate_html` expects `step.graph`, uses JSXGraph and external jsDelivr assets |
| `package.json` | no JSXGraph package is installed in the current Next.js application |
| `supabase/migrations/20261216043500_mindloom_persist_lesson_content.sql` | `lesson_content` is JSONB, must be an object and has a `pg_column_size(lesson_content) <= 262144` constraint |

The API's `format_engine_context` includes only successful executions with `validation.display_allowed=true`. The full graph result is currently carried separately in `engine_execution`, not merged into the persisted lesson.

## 3. Canonical payload goals

The canonical payload must provide:
- one source of truth for graph coordinates and state;
- stable IDs for graphs, lesson steps and graph states;
- one stored copy of each sample array;
- a deterministic relation from narration step to graph state;
- no model-generated or browser-evaluated graph geometry;
- a compact, versioned JSON shape suitable for API response and JSONB persistence;
- a clean text-only fallback when the graph capability or renderer is unavailable.

The schema is for the existing single-variable Cartesian graph capability only. It does not attempt to standardize arbitrary charts, 3D plots, circuit diagrams, chemistry structures or all 25 subject-engine visuals.

## 4. Proposed Lesson v2 envelope

Illustrative contract shape (not an implementation fixture):

```json
{
  "schema_version": "mindloom.lesson.v2",
  "title": "ফাংশনের গ্রাফ",
  "steps": [
    {
      "id": "lesson-step-001",
      "say": "প্রথমে x ও y অক্ষ চিহ্নিত করি।",
      "sequence": [],
      "draw": {
        "type": "graph",
        "content": "y = x²",
        "visual_ref": {
          "graph_id": "graph-001",
          "state_id": "graph-state-001"
        }
      }
    }
  ],
  "visuals": {
    "graphs": [
      {
        "id": "graph-001",
        "schema_version": "mindloom.graph.v1",
        "kind": "cartesian_single_variable",
        "expression": {
          "canonical": "x**2",
          "display": "y = x²",
          "variable": "x"
        },
        "axes": {
          "x_min": -5,
          "x_max": 5,
          "y_min": 0,
          "y_max": 25
        },
        "samples": {
          "xs": [],
          "ys": []
        },
        "features": {
          "roots": [],
          "vertices": [],
          "intercepts": []
        },
        "states": [
          {
            "id": "graph-state-001",
            "curve_state": "none",
            "plotted_count": 0,
            "new_sample_index": null,
            "old_feature_ids": [],
            "new_feature_ids": [],
            "explore": false
          }
        ]
      }
    ]
  }
}
```

Empty arrays in this example describe schema fields only; production output must contain real engine-computed samples and feature values. Do not create fake graph data to satisfy this schema.

### 4.1 Identity and references

- `lesson.schema_version` identifies the complete lesson envelope.
- `visuals.graphs[].schema_version` independently versions graph geometry and rendering state.
- `lesson.steps[].id` is stable within the lesson.
- `graph_id` identifies one graph asset.
- `state_id` identifies one graph animation state.
- Every graph visual_ref must resolve to exactly one graph and exactly one state.
- IDs must be unique within their declared collection.
- No dangling or duplicate references are permitted.
- The API must reject or explicitly downgrade a lesson containing unresolved graph references.

### 4.2 Store geometry once

The current graph lesson state helper spreads `base` into every state, and `base` includes the full 240-point xs/ys arrays. The canonical form stores:
- axes once;
- expression metadata once;
- xs/ys once;
- roots/vertices/intercepts once;
- state deltas only in the states array.

A state stores indexes/feature references, not a copy of the entire sample set. The graph renderer resolves the state against the shared graph asset.

This prevents each step from carrying the same arrays and leaves more of the 262,144-byte JSONB allowance for narration, writing sequence and lesson metadata.

## 5. Graph state model

The current graph engine uses:
- `curve`: none/draw/full;
- `plotted`: points already placed;
- `newIdx`: point revealed in this step;
- `marksOld` / `marksNew`: highlighted features;
- `explore`: interactive exploration step;
- optional hold behavior.

Canonical state fields should use explicit names and stable feature IDs:

| Field | Meaning |
|---|---|
| `curve_state` | `none`, `draw` or `full` |
| `plotted_count` | number of sample/lesson points visible at this step |
| `new_sample_index` | optional sample index revealed at this step |
| `old_feature_ids` | previously established roots/vertex/intercept IDs |
| `new_feature_ids` | newly revealed feature IDs |
| `explore` | whether this step permits pointer interaction |
| `hold` | optional pedagogical pause before continuing |

State validation must check all indices against actual array lengths and all feature IDs against the graph's feature collection.

Do not duplicate raw point coordinates into every state. Do not allow AI-generated state fields to override graph-engine output.

## 6. Authoritative graph geometry and AI narration overlay

Graph-engine output is the only authority for:
- normalized expression;
- axis bounds;
- sampled coordinates;
- roots/vertices/intercepts;
- graph state progression;
- plotted point and curve state.

AI may produce:
- learner-level explanation;
- natural spoken wording;
- board-writing sequence;
- language variants;
- short "why" explanations.

AI must not:
- change the graph expression;
- change sample values or axis bounds;
- invent roots or vertex coordinates;
- add/remove/reorder graph states;
- claim a graph exists when execution failed.

### 6.1 Stable step alignment

The graph engine's ordered state list becomes the authoritative graph-step identity list. If an AI narration overlay is used:
1. the prompt receives immutable graph and state IDs;
2. the model returns exactly one narration/writing record for each required state ID;
3. the API validates exact ID set and order;
4. missing, duplicate or unknown IDs reject the overlay;
5. the geometry and state data are attached from the original graph result, never copied from model output.

If the AI overlay fails, the system may use the graph engine's own `say` text with a clearly declared no-sequence voice fallback, or return a labelled text-only explanation. It must not synthesize replacement graph data.

### 6.2 Writing/voice synchronization

The current AI lesson contract requires sequence units with write/pronounce/explain fields. Graph steps are currently produced as say/text/graph and do not contain this sequence.

A dedicated graph lesson adapter must decide how to provide writing units:
- generate them as a validated overlay keyed by graph state ID; or
- use a deterministic board-writing representation with separately verified pronunciation metadata.

Do not simply copy the same graph title into every step's sequence if that would make the board appear to rewrite the whole formula repeatedly. The sequence must represent the actual new writing or feature introduced in that step.

The audio timeline remains attached to the matching lesson step ID. Graph state transitions must use the same step identity as the spoken/written timeline.

## 7. API response and persistence contract

### 7.1 Response shape

The canonical `lesson` object must contain `schema_version`, `steps` and `visuals`. The API may retain an `engine_execution` summary for diagnostics, but should not return a second full copy of graph sample arrays inside it.

Recommended response:
- `lesson`: canonical, complete Lesson v2 object used by the frontend and persistence;
- `engine_execution`: compact execution receipt (capability, status, validation decision, contract hash, bounded diagnostics);
- `capability_readiness`: explicit READY/DEGRADED_TEXT_ONLY/UNAVAILABLE status.

The full geometry must have one canonical location. Avoid duplicating it in both `lesson.visuals` and `engine_execution`.

### 7.2 Persistence

The current API stores only `lesson` in `learning_sessions.lesson_content`; `engine_execution` is not part of that JSONB field. Therefore the complete graph asset must be merged into `lesson` before persistence.

The migration enforces:
- JSONB object type;
- maximum `pg_column_size` of 262,144 bytes.

Required:
- measure actual serialized/stored size for representative and maximum supported graph lessons;
- enforce a smaller application-level budget with headroom, chosen from measurements;
- if a lesson exceeds the database limit, do not silently drop graph data or report it as saved;
- if text-only fallback is chosen, make the degradation explicit before saving;
- verify that session reload preserves the same graph schema version, IDs, arrays and references.

Legacy sessions without a schema version remain readable through an explicit legacy lesson-v1 adapter. Do not reinterpret old `draw.expression` strings as trusted graph geometry.

## 8. Current Next.js renderer contract

### 8.1 Recommended renderer

Use a native React SVG renderer in the existing Next.js board:
- no additional plotting dependency required;
- no external CDN required;
- consumes only validated numeric arrays and axes;
- can animate the curve and reveal points from state IDs;
- uses React text nodes for labels;
- does not evaluate the expression string.

This is the smallest dependency footprint for the existing single-variable 2D graph contract. The Python standalone LessonPlayer may remain a separate legacy renderer only until its usage is established; it must not become a second canonical schema.

### 8.2 Coordinate mapping

For an SVG viewport with plot rectangle `(left, top, width, height)`:

[
p_x = left + rac{x - x_{min}}{x_{max} - x_{min}} cdot width
]

[
p_y = top + rac{y_{max} - y}{y_{max} - y_{min}} cdot height
]

The renderer must:
- reject non-finite inputs;
- require increasing x bounds and non-degenerate y bounds;
- clip the curve to the plot rectangle;
- render axes/ticks/labels from numeric metadata;
- animate the curve using SVG stroke progression or visible sample count;
- reveal points/markers using the graph state's feature IDs;
- support responsive sizing without mutating graph data;
- use accessible title/description and a textual fallback.

If the renderer does not implement the `explore` interaction, it must not show the "drag the point" instruction. Either implement pointer movement by bounded interpolation over precomputed samples or mark the state non-interactive.

### 8.3 Security boundary

- Never pass raw `expression.canonical` into `eval`, `Function`, a browser expression parser or HTML injection.
- Use numeric arrays only for the path.
- Use React text nodes for `expression.display`, labels and captions.
- Do not use `dangerouslySetInnerHTML` for graph content.
- Validate the payload again at the client boundary for robustness, but server-side validation remains authoritative.
- Enforce sample count and payload size before rendering to avoid unbounded SVG path creation.

### 8.4 Existing client normalization change required

Current `app/page.tsx` explicitly reconstructs `draw` from only `type`, `content` and `expression`. A future schema implementation must preserve:
- lesson schema version;
- `lesson.visuals.graphs`;
- each step ID;
- `draw.visual_ref`;
- all validated sequence fields.

The TypeScript types must describe the complete canonical schema rather than use untyped/unknown graph fields. A type-only change is not enough: the `setLesson` normalization must retain the graph asset and references.

## 9. Legacy Python renderer boundary

`src/engines/lesson_player.py`:
- renders `step.graph` geometry;
- builds JSXGraph boards and interactive states;
- imports JSXGraph CSS/JS from jsDelivr CDN;
- serializes items into a script payload.

The active API/Next path does not import or call `LessonPlayer.generate_html`. Therefore:
- do not cite its existence as proof the current UI displays graph-engine output;
- do not build a second graph payload for it;
- either adapt it to the canonical GraphLesson v1 schema or retire it after verifying whether any external caller depends on it;
- if it remains, pin/localize the browser library and test CDN-unavailable behavior rather than relying on a third-party runtime CDN without a fallback.

## 10. End-to-end data flow

```text
QuestionRouter
    |
    v
TaskPlanner (graph_engine candidate)
    |
    v
ExecutionOrchestrator
    |
    v
GraphEngine -> GraphLesson v1
    |
    v
EngineOutputValidator + independent sample verifier
    |
    +---- failure -> explicit UNAVAILABLE / text-only fallback
    |
    v
Graph narration/writing overlay keyed by graph state IDs
    |
    v
LessonAssembler -> Lesson v2 {steps + visuals.graphs}
    |
    +----> API response (one canonical graph payload)
    |
    +----> learning_sessions.lesson_content JSONB
    |
    v
Next.js setLesson normalization (preserve IDs and visuals)
    |
    v
Native SVG renderer (numeric samples only)
    |
    v
Step/audio timeline advances the matching graph state
```

## 11. Required test/evidence plan

| ID | Layer | Evidence |
|---|---|---|
| CAN432-01 | Schema | Lesson v2 and GraphLesson v1 schema validation, unknown version rejected |
| CAN432-02 | Identity | duplicate IDs, dangling graph refs and dangling state refs rejected |
| CAN432-03 | Canonicalization | samples appear once per graph asset, not once per step |
| CAN432-04 | Graph engine | real 240-point output has finite arrays, ordered x samples and valid bounds |
| CAN432-05 | Overlay | narration IDs exactly match graph state IDs; no geometry fields accepted from AI |
| CAN432-06 | API | successful graph result becomes one complete lesson visual asset |
| CAN432-07 | Failure | graph dependency/validator failure yields no graph type and no false success |
| CAN432-08 | Persistence | saved JSONB remains below measured application budget and reloads losslessly |
| CAN432-09 | Frontend normalization | setLesson retains graph assets and references |
| CAN432-10 | Browser | native SVG displays axes, curve, points and labels at desktop/mobile sizes |
| CAN432-11 | Timeline | next/previous/audio seek selects the matching graph state |
| CAN432-12 | Interaction | explore prompt shown only when the renderer supports bounded interaction |
| CAN432-13 | Security | malicious/unknown expression rejected server-side; browser never evaluates raw expressions |
| CAN432-14 | Legacy | v1 text-only lesson still displays; legacy graph strings do not become trusted geometry |
| CAN432-15 | Size | worst-case supported lesson measured against 262,144-byte database check |

Use the real graph engine and an independently computed expected result. No synthetic "success" payloads, dummy fixtures, mocked geometry or test-only production paths.

## 12. Decision matrix

| Option | Benefits | Costs/risks | Recommendation |
|---|---|---|---|
| Duplicate graph arrays inside each lesson step | easiest initial mapping | repeated payload, JSONB budget pressure, inconsistent copies | reject |
| Keep geometry only in engine_execution | no AI lesson schema change | frontend ignores it; DB does not persist it; diagnostics payload duplicates execution internals | reject |
| Canonical graph asset once + step references in Lesson v2 | one source of truth, compact, persistable, timeline-safe | requires schema/API/UI integration | **preferred** |
| Continue Python JSXGraph HTML as primary renderer | existing graph renderer code | not wired to Next API; external CDN; separate payload contract | not preferred for current app |
| Native React SVG renderer | zero new plotting dependency, no CDN, numeric-only rendering | custom accessibility/interaction/animation work | **preferred current UI renderer** |

## 13. Acceptance gates

- [ ] One canonical graph payload version is approved.
- [ ] Graph geometry is stored once and referenced by stable step/state IDs.
- [ ] AI narration/writing cannot modify graph coordinates or graph states.
- [ ] API response and persisted `lesson_content` contain the same canonical Lesson v2 object.
- [ ] The API does not return duplicate full graph arrays in both lesson and engine_execution.
- [ ] Payload size is measured and stays below the 262,144-byte database constraint with headroom.
- [ ] Current Next.js normalization preserves the full graph payload.
- [ ] Active browser renderer draws from numeric arrays only and uses no raw-expression evaluation.
- [ ] Graph state changes follow the same step/audio timeline.
- [ ] Text-only fallback is explicit and never labelled graph success.
- [ ] Legacy lessons remain readable without misclassifying raw expressions as validated geometry.
- [ ] No source, frontend, tests, dependencies, CI, worker, database, PR, merge or deployment changed by this batch.

## 14. Status and next batch

Graph payload canonicalization is proposed but not implemented. The recommended design is a single GraphLesson v1 asset embedded in a Lesson v2 envelope, with state references and a native SVG renderer in the current Next.js app.

**Next Batch 433 — D-01 Graph Schema Field-Level Limits, JSONB Size Budget and Deterministic Serialization.**

- Derive exact field types, maximum lengths, sample/feature/state counts and JSON size budget from source and database constraints.
- Define canonical JSON serialization, hash boundaries and stable IDs.
- Specify finite-number, rounding and numeric precision rules without changing the graph mathematics silently.
- Define lossless persistence/reload and compatibility for existing lesson-v1 records.
- Documentation-only; no schema migration, code, tests, dependencies, frontend, CI or deployment changes.
