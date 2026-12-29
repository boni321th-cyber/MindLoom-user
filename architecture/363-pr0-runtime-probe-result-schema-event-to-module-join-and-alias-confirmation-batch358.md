# PR0 Runtime Probe Result Schema, Event-to-Module Join and Alias Confirmation Decision Rules — Batch 358

**Document ID:** MINDLOOM-ARCH-363  
**Research batch:** 358  
**Status:** IN_RESEARCH / DRAFT — join and alias evidence contract; no runtime probe or receipt emitted  
**Pinned repository baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Python source reference:** CPython v3.12.16  
**Parent:** Documents 351–357

---

## 1. Executive result

A runtime import receipt must not equate an audit event, a module-cache entry, a module origin and a module execution. These are distinct evidence types.

This batch defines:
- a normalized module observation record;
- the event-to-module join rules;
- origin verification against the pinned source manifest;
- same-file/different-module-name alias classification;
- confidence levels that avoid overstating duplicate execution;
- consistency invariants for the first isolated probe.

Key decision:

**Two sys.modules keys pointing to distinct module objects whose ModuleSpec origins map to the same pinned source file confirm duplicate module identities from one origin. They do not, by themselves, prove exactly how many times module code executed.**

A cache-miss audit event plus a later module snapshot strengthens the link. A loader execution receipt would be needed for direct execution confirmation, but adding loader wrappers changes the import system and is not approved for the initial probe.

## 2. Evidence entities

### 2.1 ImportAuditEvent

The event records:
- event_id and sequence;
- process/thread/invocation identity;
- event name;
- requested module name;
- filename argument state;
- event-time sys.path/meta_path/path_hooks digests;
- caller attribution state and static candidate IDs;
- capture phase;
- callback/drop status.

The event is a cache-miss import-path observation under the Batch 354 coverage model. It does not provide a resolved module path or loader completion.

### 2.2 ModuleObservation

Each snapshot record contains:
- snapshot_id and capture_phase;
- sys.modules key;
- module object kind (MODULE, NONE_SENTINEL, NON_MODULE, MISSING);
- receipt-local object token;
- module __name__;
- module __package__;
- module __spec__.name;
- module __spec__.origin;
- module __file__;
- loader qualified type;
- package search locations, when present;
- module kind (SOURCE, BYTECODE, EXTENSION, BUILTIN, FROZEN, NAMESPACE, CUSTOM, UNKNOWN);
- repository-relative origin path or opaque external-origin digest;
- pinned source-manifest entry ID/blob SHA when matched;
- origin verification state.

Do not serialize arbitrary module/loader reprs, locals, private absolute paths or loader_state contents.

### 2.3 Module object identity

Within one snapshot:
- take a stable copy of sys.modules;
- inspect exact module objects only;
- group keys by object identity using a receipt-local token;
- never persist raw id() values;
- if a value is None, preserve NONE_SENTINEL;
- if a value is not an exact ModuleType, mark NON_MODULE and avoid calling arbitrary attributes.

Across snapshots:
- retain object tokens only within one process receipt;
- if the same object is observed again, preserve its token;
- if an object is removed and a later object appears under the same key, assign a new token;
- identity token generation must guard against id reuse by retaining a safe weak/strong identity reference or verifying object identity before reusing a token;
- if identity continuity cannot be proven, assign a new token and mark continuity UNKNOWN.

The initial probe may restrict detailed object tracking to repository/test modules and the explicit alias candidates to keep memory bounded.

## 3. Module origin semantics

Python documents that module.__spec__.origin and module.__file__ are often equivalent but are not synchronized; either may be changed independently. Therefore the receipt must store both and compare them rather than assume equality. See https://docs.python.org/3.12/library/importlib.html#importlib.machinery.ModuleSpec.

Rules:
- __spec__.name is the import-system fully qualified name;
- __spec__.origin is the loader's declared origin;
- __file__ is the module's file attribute, when present;
- loader type identifies the loader implementation, not proof of successful execution;
- namespace packages may have origin=None and multiple submodule search locations;
- built-in/frozen modules may have no filesystem origin;
- extension modules may have a binary origin and no Python source;
- custom loaders may use non-filesystem origins.

If __spec__.origin and __file__ disagree, report ORIGIN_ATTRIBUTE_MISMATCH. Do not select whichever path appears to be inside the repository.

### 3.1 Pinned-source origin verification

A module origin is VERIFIED_REPOSITORY_SOURCE only if:
1. it maps unambiguously to a repository-relative path under the pinned checkout root;
2. the path is present in the fixed source manifest;
3. the source snapshot is read-only or independently verified against the pinned Git blob;
4. the origin is not a symlink escape or external path;
5. the relevant source manifest blob SHA is recorded.

The runtime probe must not hash arbitrary external files or follow origin paths outside the approved checkout. External origins receive an opaque digest and EXTERNAL_ORIGIN status.

### 3.2 Origin verification states

- REPOSITORY_SOURCE_VERIFIED;
- REPOSITORY_PATH_UNVERIFIED;
- ORIGIN_ATTRIBUTE_MISMATCH;
- EXTERNAL_ORIGIN;
- NAMESPACE_NO_SINGLE_ORIGIN;
- BUILTIN_ORIGIN;
- FROZEN_ORIGIN;
- EXTENSION_ORIGIN;
- CUSTOM_ORIGIN;
- ORIGIN_MISSING;
- ORIGIN_UNSAFE.

Only REPOSITORY_SOURCE_VERIFIED can support same-pinned-file alias confirmation.

## 4. Event-to-module join algorithm

The join is performed after the phase snapshot, not inside the audit callback.

For each import audit event:
1. use the exact requested_module_name;
2. locate that exact key in the first eligible later sys.modules snapshot for the same process;
3. if absent, inspect loader/discovery error records for the same requested module;
4. if present, attach the module observation ID and object token;
5. verify module __spec__.name and origin independently;
6. map origin to the pinned source manifest only if all origin rules pass;
7. record all competing events/snapshots when the join is not one-to-one.

### 4.1 Join states

| State | Evidence | Permitted claim |
|---|---|---|
| EVENT_OBSERVED_ONLY | cache-miss audit event | request reached the observed cache-miss path |
| EVENT_MODULE_PRESENT | event + exact module key in later snapshot | module key was present after event phase |
| EVENT_ORIGIN_VERIFIED | event + module + pinned origin | event is associated with a module object from that pinned source |
| EVENT_FAILURE_CONFIRMED | event + matching loader/import error | a specific import failure was recorded |
| EVENT_OUTCOME_UNKNOWN | event but no module/error evidence | unresolved outcome |
| MODULE_PRESENT_NO_EVENT | module snapshot but no matching event | may be preloaded, cache hit or importlib API; no request inferred |
| MULTIPLE_EVENTS_SAME_KEY | several events map to one later key | join is many-to-one; do not choose one event |
| EVENT_KEY_AMBIGUOUS | module name or snapshot identity cannot be reconciled | unresolved |
| MODULE_REMOVED_AFTER_EVENT | module appears in one snapshot and is absent later | removal/temporary patch possible; no failure inferred |

A later snapshot may contain a module loaded by a cache hit or importlib API not represented in the event stream. Conversely, an event may have occurred for a request that failed and left no module entry. Do not force a one-to-one mapping.

### 4.2 Discovery loader joins

During TestLoader.discover:
- caller attribution may identify unittest.loader._get_module_from_name;
- event requested_module_name identifies the target module name;
- loader discovery record identifies the file path and package/module name mapping;
- TestLoader.errors and _FailedTest entries provide failure evidence;
- the target module's later sys.modules observation provides object/origin evidence.

The loader caller is not the test module's source callsite. Keep importer and imported target as separate graph nodes.

## 5. Alias confirmation decision rules

Static candidates in the pinned source:
- bare name: subject_topic_benchmark;
- package-qualified name: tests.subject_topic_benchmark;
- both are expected to resolve to tests/subject_topic_benchmark.py under the current unittest discovery path assumptions.

The runtime receipt must apply this matrix:

| Runtime observation | Classification | Duplicate module identity? | Duplicate code execution proven? |
|---|---|---:|---:|
| Only bare key present | ONE_NAME_OBSERVED | no | no |
| Only package key present | ONE_NAME_OBSERVED | no | no |
| Both keys point to same object token | ALIAS_KEYS_SAME_OBJECT | no | no |
| Both keys point to distinct objects, same verified source origin | SAME_ORIGIN_DISTINCT_OBJECTS | yes | not directly |
| Both keys point to distinct objects, one/both origins unverified | DISTINCT_OBJECTS_ORIGIN_UNVERIFIED | yes, but source relation unproven | no |
| Both keys point to same path string but spec origins disagree | ORIGIN_ATTRIBUTE_MISMATCH | unresolved | no |
| Both keys point to different verified source blobs | DIFFERENT_SOURCE_ORIGINS | not same-file alias | no |
| One key is a fake/non-module object | TEST_OR_NONMODULE_CACHE_ENTRY | unresolved | no |
| Namespace package or origin=None | NAMESPACE_ORIGIN_UNRESOLVED | unresolved | no |

### 5.1 What confirms duplicate module identity

The minimum confirmation is:
- both exact sys.modules keys exist in the same process snapshot;
- both values are module objects;
- object tokens are distinct;
- both ModuleSpec origins are independently verified to the same pinned source blob;
- the snapshot is complete and not marked partial;
- no module-cache mutation/patch ambiguity is present for those keys at the snapshot phase.

This confirms two module identities for the same source origin. It is stronger than a static import candidate and does not rely on module-name similarity.

### 5.2 What would prove module code executed twice

The standard audit event does not report loader execution completion. A post-import module snapshot also does not count executions.

Direct execution proof would require additional evidence such as a loader execution receipt or a source-controlled execution sentinel. Both are outside the initial non-invasive probe:
- wrapping SourceFileLoader/exec_module alters loader behavior and import-system state;
- adding a module-level sentinel changes source code and can affect semantics;
- a Python profile/trace hook is invasive and may be overwritten or alter performance.

Therefore the initial report must say SAME_ORIGIN_DISTINCT_OBJECTS, not MODULE_EXECUTED_TWICE.

## 6. Duplicate path entry correlation

For each alias observation:
- compare ordered sys.path snapshots before discovery, after discovery and after execution;
- count occurrences of repository root and tests root;
- preserve order and duplicate count;
- compare event-time path digests for the relevant import events;
- record whether tests path was inserted by TestLoader;
- record whether repository root count increased between phases.

A duplicate root path entry plus two distinct module objects strengthens the explanation that the same file was resolved under two module names. It does not prove the path insertion caused the alias; the import-name mapping and verified origins establish the alias relation.

## 7. Test-double and sys.modules mutation caveat

Batch 352 identified three test modules that temporarily patch sys.modules. Such patches can:
- provide fake modules without an import event;
- remove/replace entries within a test body;
- restore original entries before AFTER_EXECUTION snapshot.

Therefore:
- static patch contexts remain source evidence;
- BEFORE/AFTER_DISCOVERY and AFTER_EXECUTION snapshots may not reveal transient patch state;
- absence of a fake module from final snapshot does not prove it was never installed;
- no cache-hit import event is inferred from a fake module;
- the first probe does not monkeypatch dict/list internals or trace every sys.modules write.

If transient patch attribution is required later, it needs a separately reviewed, invasive experiment. It is not required to establish the persistent benchmark module alias candidate.

## 8. Consistency invariants

- Every event references one process/invocation and one capture phase.
- Every module observation references one snapshot.
- Every object token is unique within the receipt and maps to at least one module key.
- One object token may map to multiple keys; this is an alias relation, not duplicate objects.
- Distinct object tokens cannot be merged because module names or paths look similar.
- Every VERIFIED_REPOSITORY_SOURCE origin maps to exactly one pinned manifest entry.
- ModuleSpec.origin and __file__ are both retained; mismatch is explicit.
- An event without a later module observation remains EVENT_OUTCOME_UNKNOWN unless a matching failure record exists.
- A module present without an event is not labelled imported during the capture window.
- Several events may map to one module key; event count is not module execution count.
- A duplicate module identity finding requires two distinct object tokens in the same process snapshot.
- No duplicate execution claim is made without loader-execution evidence.

## 9. Runtime receipt result schema additions

### Event-to-module relationship
- join_id;
- event_id;
- module_observation_id;
- snapshot_id;
- join_state;
- join_confidence;
- origin_verification_state;
- loader_error_id, if applicable;
- ambiguity_reason.

### Module alias relationship
- alias_relation_id;
- module_key_a;
- module_key_b;
- object_token_a;
- object_token_b;
- origin_a;
- origin_b;
- source_manifest_entry_id;
- alias_state;
- evidence_ids;
- limitations.

### Path relation
- path_transition_id;
- before_snapshot_id;
- after_snapshot_id;
- duplicate_root_count_before/after;
- tests_root_position_before/after;
- relevant event IDs;
- attribution_state.

Counts are exact integers within the selected JSON interoperability range. Paths are repository-relative or opaque digests. Raw absolute workspace paths are excluded from public receipts.

## 10. Acceptance vectors

- [ ] Event module name joins only to an exact sys.modules key.
- [ ] Event filename argument is never used as a resolved origin.
- [ ] ModuleSpec.name, ModuleSpec.origin and module.__file__ are recorded separately.
- [ ] Origin/file disagreement is explicit.
- [ ] Namespace/builtin/frozen/extension/custom modules are classified separately.
- [ ] Repository origin maps to a pinned source-manifest blob.
- [ ] Two module keys pointing to one object are classified as aliases, not duplicates.
- [ ] Two distinct module objects with same verified origin are classified SAME_ORIGIN_DISTINCT_OBJECTS.
- [ ] No MODULE_EXECUTED_TWICE claim is made without loader execution evidence.
- [ ] Multiple audit events mapping to one module key remain many-to-one.
- [ ] Missing module with loader error is distinguished from missing module without error.
- [ ] Cache-hit/importlib API module presence is not treated as a captured event.
- [ ] Transient sys.modules patch contexts are not inferred from final snapshots.
- [ ] Path duplicates are correlated but not overstated as causal proof.
- [ ] Parent verifier recomputes all join and alias invariants.

These are future acceptance requirements. No runtime probe or test was executed.

## 11. Finding codes

- JOIN001 — audit event has no matching later module key.
- JOIN002 — multiple events map to one module observation.
- JOIN003 — event/module process or phase identity mismatch.
- JOIN004 — event target name and ModuleSpec.name disagree.
- JOIN005 — module origin cannot be mapped to pinned source manifest.
- JOIN006 — ModuleSpec.origin and module.__file__ disagree.
- JOIN007 — module snapshot incomplete or cache mutated during capture.
- ALIAS001 — two keys point to the same module object.
- ALIAS002 — distinct module objects share one verified source origin.
- ALIAS003 — distinct module objects have unverified origins.
- ALIAS004 — candidate alias is not observed in this invocation.
- ALIAS005 — transient sys.modules patch prevents persistent-state conclusion.
- ALIAS006 — duplicate execution claim attempted without loader execution evidence.
- PATH008 — path duplicate observed but causal mutator not established.
- PATH009 — event-time path digest does not match declared snapshot state.

## 12. Open decisions

- Whether detailed module snapshots should cover all repository modules or only source/test/optional dependency modules plus a bounded external summary.
- Whether object identity references should be held strongly until process exit or tracked with weak references.
- Whether the first probe should include a dedicated safe failed-import test case.
- Whether the alias decision should require both audit events or accept verified module snapshots when one import was a cache hit.
- Whether a future loader execution probe is justified after the non-invasive probe results are reviewed.

## 13. Next batch

**Batch 359 — PR0 Runtime Probe Acceptance Gate, Evidence Review Checklist and Stop/Go Decision.**

- Consolidate the runtime probe preconditions and all receipt/alias/path invariants.
- Define the exact evidence needed to approve one isolated probe run.
- Define stop conditions for parity failure, partial hook coverage, unexpected imports or source-tree drift.
- Specify how the probe result feeds back into the architecture and implementation authorization gate.
- Documentation-only; no runtime probe, tests, parser, workflow, source or dependency changes.
