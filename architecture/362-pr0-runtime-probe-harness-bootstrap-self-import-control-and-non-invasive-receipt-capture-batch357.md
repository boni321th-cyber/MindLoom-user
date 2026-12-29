# PR0 Runtime Probe Harness Bootstrap, Audit-Hook Self-Import Control and Non-Invasive Receipt Capture — Batch 357

**Document ID:** MINDLOOM-ARCH-362  
**Research batch:** 357  
**Status:** IN_RESEARCH / DRAFT — bootstrap and capture design; no runtime probe or harness implemented  
**Pinned repository baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Python source reference:** CPython v3.12.16  
**Parent:** Documents 353–356

---

## 1. Executive result

The preferred probe harness must install telemetry after the standard unittest runtime has been imported but before TestProgram begins discovery. The audit callback itself must not import modules, perform I/O, inspect arbitrary object representations or mutate the import system.

The minimal design is:
1. start a dedicated subprocess using the exact Python patch/build resolved by the workflow, with the same repository-root working directory; CPython v3.12.16 is the source-reference implementation, not a patch version pinned by the current workflow;
2. import the same standard unittest entry modules that the CLI needs;
3. import only the small telemetry primitives required before hook installation;
4. capture and hash a bootstrap receipt;
5. install a non-raising Python audit hook and verify it with a sentinel;
6. invoke TestProgram with the same discovery arguments, one custom TestLoader and one custom TextTestRunner/result class;
7. capture phase snapshots and bounded import events;
8. disable event capture after test execution;
9. only then import JSON/hash/serialization helpers and write the child receipt;
10. let the parent validate the child exit code, output size, schema, digests and evidence reconciliation.

This is deliberately diagnostic. It cannot make a Python-level audit hook tamper-proof, and it does not capture imports before the hook-confirmed boundary.

## 2. Exact CLI bootstrap comparison

CPython 3.12.16's unittest entry point imports unittest.main and invokes its TestProgram with module=None. TestProgram parses the discover command, constructs/uses the configured TestLoader, calls discover once and then runs the suite.

Pinned source:
- https://github.com/python/cpython/blob/v3.12.16/Lib/unittest/__main__.py
- https://github.com/python/cpython/blob/v3.12.16/Lib/unittest/main.py
- https://github.com/python/cpython/blob/v3.12.16/Lib/unittest/runner.py
- https://github.com/python/cpython/blob/v3.12.16/Lib/unittest/loader.py

The existing workflow command remains the baseline:
python -m unittest discover -s tests -v

The wrapper must use the same TestProgram argument path:
- module=None;
- sys.argv equivalent to discover -s tests -v;
- same cwd and Python startup mode;
- same TestProgram defaults;
- custom loader subclass passed as testLoader;
- custom TextTestRunner subclass passed as testRunner;
- no additional discovery call.

A custom TestLoader subclass may wrap discover with snapshots, but it must delegate to the standard implementation exactly once with unchanged arguments. A custom TextTestRunner may supply a result class that records lifecycle callbacks while preserving standard TextTestRunner output and execution semantics.

## 3. Bootstrap import inventory

### 3.1 Standard unittest imports

CPython 3.12.16 unittest main/loader/runner imports include:
- sys, argparse, os, warnings;
- unittest.loader, unittest.runner, unittest.signals;
- time, result, case, suite, util;
- traceback, types, functools, fnmatch;
- signal, weakref.

These are part of the ordinary unittest CLI bootstrap in the inspected CPython v3.12.16 source and are expected before discovery. The current workflow selects python-version 3.12 rather than an exact patch, so the actual CI runtime must be captured from the probe process; the harness must record its actual bootstrap module snapshot rather than assume this list is complete across patch versions.

### 3.2 Telemetry-specific imports

Before hook installation, only import additional modules required for:
- bounded thread-safe event capture;
- monotonic timestamp source, if not already loaded;
- path/module snapshot primitives.

Prefer modules already loaded by the standard unittest bootstrap. If a required primitive is not loaded, import it before installing the hook and record it as HARNESS_BOOTSTRAP, not as a target test dependency.

Do not import json, hashlib, traceback formatting helpers or large diagnostic libraries from the audit callback. They may be imported after capture has been disabled.

### 3.3 Bootstrap receipt

Record:
- exact Python implementation/version/build;
- argv and original argv;
- cwd;
- runtime flags relevant to import path;
- environment allowlist profile digest;
- pre-hook sys.path/sys.modules/finder snapshot;
- harness module names and origins;
- hook implementation digest;
- event capture start phase;
- telemetry modules loaded before the hook.

This snapshot is the actual state at hook installation, not a claim about the pristine process startup state.

## 4. Hook installation sequence

1. Parent launches the child with no secrets and no network access.
2. Child verifies expected commit/tree and working directory.
3. Child imports the standard unittest entry modules.
4. Child imports any minimal lock/timing primitives not already present.
5. Child captures PRE_HOOK bootstrap state.
6. Child creates bounded event storage and per-thread reentrancy state.
7. Child calls sys.addaudithook with the non-raising callback.
8. Child emits the private sentinel event.
9. Child verifies the sentinel record is present.
10. Child captures HOOK_CONFIRMED state.
11. Child starts TestProgram discovery only after successful sentinel verification.

If the sentinel is absent or a prior hook blocks installation, the process may continue only in an explicitly permitted PARTIAL diagnostic mode. It cannot claim audit event coverage.

Python's documentation states that sys.addaudithook itself emits an audit event and that an existing hook raising RuntimeError can prevent a new Python hook from being installed while suppressing that exception. https://docs.python.org/3.12/library/sys.html#sys.addaudithook.

## 5. Callback self-import and self-observation controls

### 5.1 No imports in callback

The callback must use only:
- built-in strings, tuples, lists, integers and dictionaries;
- sys functions/objects already present;
- preloaded monotonic clock function;
- preallocated lock and thread-local/reentrancy state;
- safe type-name extraction.

It must not call importlib, inspect, traceback, pathlib, json, hashlib, logging, repr or any helper that may import modules.

### 5.2 Deferred serialization

The callback stores bounded primitive event records and snapshots. It does not serialize or hash inside the import event.

After AFTER_EXECUTION snapshot:
- set capture_enabled=false;
- record CAPTURE_CLOSED;
- verify callback/drop counters;
- only then import json/hashlib or other serialization modules;
- serialize and digest the receipt;
- classify any post-capture imports as HARNESS_SERIALIZATION, not target test imports.

The hook remains installed for the process lifetime, but the callback ignores events after capture is closed. Do not attempt to remove the hook.

### 5.3 Reentrancy guard

If optional caller attribution uses sys._getframe:
- set a thread-local guard before calling it;
- nested sys._getframe audit events return immediately;
- do not append nested frame-inspection events to the import stream;
- bound stack depth;
- never store frame objects or locals;
- clear the guard even if capture fails.

The outer import event remains recorded even when caller capture fails.

## 6. Event buffer and concurrency

- Use a fixed-capacity buffer with a configured event ceiling.
- Use a short critical section for sequence assignment and append, or a per-thread buffer plus deterministic merge.
- The selected strategy and lock primitive are part of the harness contract.
- Use monotonic_ns for temporal ordering; wall-clock timestamps are receipt metadata only.
- Preserve thread-local event order and global observed sequence.
- If the buffer is full, increment an explicit dropped counter; do not silently discard.
- If lock acquisition, append or frame extraction fails, increment a telemetry-error counter.
- Any dropped event or callback error makes event coverage PARTIAL.
- The callback must not perform blocking disk/network I/O.

The runtime contract must specify whether the interpreter is a standard GIL-enabled CPython build. If a free-threaded build is supported later, sequence assignment and buffer correctness require a separate concurrency proof.

## 7. Event argument normalization

For each import event:
- copy module name as an exact string where valid;
- record filename argument as NONE when the C implementation supplies None;
- copy sys.path immediately and preserve order/duplicates;
- accept only exact string entries; record opaque entry type otherwise;
- capture meta_path/path_hooks as safe qualified type names only;
- never call finder methods or hook callables;
- never serialize arbitrary object reprs or attributes;
- compute path/finder digests after capture closes, using canonical serializer;
- keep source target origin as a later module-snapshot relationship.

If sys.path/meta_path/path_hooks are replaced with unexpected object types, mark the event snapshot PARTIAL instead of invoking user-defined iteration/repr methods.

## 8. Snapshot capture points

### 8.1 Path and finder snapshots

Capture at:
- PRE_HOOK;
- HOOK_CONFIRMED;
- BEFORE_DISCOVERY;
- AFTER_DISCOVERY;
- BEFORE_EXECUTION;
- AFTER_EXECUTION;
- CAPTURE_CLOSED.

Preserve sys.path order and duplicates. Do not sort or deduplicate.

### 8.2 sys.modules snapshots

Use a stable copy of sys.modules before iterating, because modules can be added/removed while code executes and Python's documentation recommends copying the mapping before iteration.

For each key:
- exact module key;
- exact ModuleType entries only, otherwise opaque classification;
- module __name__/__package__ from safe module dictionary fields;
- __file__ and __spec__ origin only when safely available;
- loader type name;
- receipt-local object token grouping keys that point to the same object;
- capture phase.

Never persist raw id() values. Use them only transiently to group identical objects within the current snapshot.

Python documentation: https://docs.python.org/3.12/library/sys.html#sys.modules.

### 8.3 Snapshot failure

If a snapshot cannot be completed safely:
- record the snapshot attempt and error code;
- preserve any partial count only as diagnostic;
- mark the receipt PARTIAL;
- never substitute an empty module map.

## 9. TestLoader and TestResult integration

### 9.1 Loader

- Subclass the exact TestLoader used by the current workflow.
- Override discover only to capture BEFORE_DISCOVERY and AFTER_DISCOVERY.
- Call super().discover exactly once with unchanged start_dir, pattern and top_level_dir.
- Copy TestLoader.errors after the call.
- Return the original suite unchanged.
- Do not override _find_tests, _find_test_path or _get_module_from_name in the first probe.

### 9.2 Runner and result

- Subclass TextTestRunner without changing failfast, buffer, warnings, verbosity or duration defaults.
- Supply a TestResult subclass that delegates to the standard implementation and records callbacks.
- Capture startTestRun/stopTestRun, startTest/stopTest, success/failure/error/skip/expectedFailure/unexpectedSuccess/subTest.
- Do not change test order or invoke tests twice.
- Preserve standard result object and exit-code semantics; parent receives a structured child exit status after receipt serialization.

### 9.3 Exit behavior

The standard TestProgram exits with:
- exit code 5 when zero tests ran and none were skipped;
- exit code 0 when result.wasSuccessful() is true;
- exit code 1 otherwise.

The wrapper may defer process exit until the receipt is written, but it must reproduce these semantics exactly. A receipt serialization failure must produce a nonzero child exit and cannot overwrite the original test result with a false success.

CPython source: https://github.com/python/cpython/blob/v3.12.16/Lib/unittest/main.py.

## 10. Harness self-import classification

Every import event must be classified as one of:
- HARNESS_BOOTSTRAP;
- TEST_DISCOVERY_LOADER;
- TEST_MODULE_TOP_LEVEL;
- TEST_EXECUTION_LAZY;
- APPLICATION_MODULE;
- OPTIONAL_DEPENDENCY;
- TELEMETRY_SERIALIZATION;
- UNKNOWN_CALLER.

Classification is based on the captured phase and safe caller/module evidence. It is not based solely on module-name prefixes.

Imports before HOOK_CONFIRMED are outside the event stream. Imports after CAPTURE_CLOSED are ignored by the receipt hook. Telemetry serialization imports must never be mixed into the target runtime import graph.

## 11. No-network/no-secret command contract

The future probe subprocess must:
- use the pinned main commit/tree;
- run only the standard-library unit-test job scope;
- have no GROQ_API_KEY or other provider secrets;\n- have no readable .git/config checkout credential; actions/checkout@v4 currently persists GITHUB_TOKEN in local Git config by default unless persist-credentials is disabled;
- have no database credentials or production URLs;
- have network disabled at OS/container boundary;
- have read-only source and a per-run writable output directory;
- have explicit CPU/memory/time/output limits;
- not run topic-benchmark or web-build jobs;
- not install dependencies during the probe;
- not alter the repository or upload an artifact without separate approval.

The current unit-tests job has no GROQ_API_KEY environment binding, but actions/checkout@v4 defaults persist-credentials to true and stores the read-only workflow token in the local Git config. Therefore the child must not receive the .git directory, or a separately approved checkout must set persist-credentials: false. The current workflow also has no explicit network sandbox or unit-tests timeout. These are blockers for claiming a no-secret/no-network isolated probe. This is a design contract only; no command was executed in this batch.

## 12. Acceptance vectors

- [ ] Harness imports and pre-hook modules are recorded.
- [ ] Hook is installed before discovery and sentinel-confirmed.
- [ ] Callback executes no imports, serializer, filesystem or network calls.
- [ ] Callback reentrancy is bounded and nested sys._getframe event is ignored.
- [ ] Buffer is bounded and overflow is visible.
- [ ] Concurrent import events have unique sequence numbers.
- [ ] Event-time path state preserves order and duplicates.
- [ ] sys.modules snapshot uses a stable copy and does not invoke arbitrary module reprs.
- [ ] TestLoader.discover is called exactly once with unchanged arguments.
- [ ] The exact returned suite is executed once.
- [ ] TestResult subclass delegates to standard lifecycle behavior.
- [ ] TestProgram exit code semantics are preserved.
- [ ] Capture is disabled before serialization imports.
- [ ] Harness/telemetry imports are not classified as target dependencies.
- [ ] Child receipt is independently verified by parent.
- [ ] No network, secrets, database or live model benchmark is available.

These are future acceptance requirements; no hook, runner, test, probe or workflow was implemented.

## 13. Open decisions

- Whether the wrapper should instantiate TestProgram directly or call the unittest.main alias.
- Exact pre-hook module inventory for the actual Python 3.12 patch/build resolved by CI.
- Whether _thread/threading primitives are already loaded or require explicit bootstrap import.
- Whether frame attribution is enabled in the first probe or deferred.
- Whether sys.modules snapshot should record only repository/test modules or all modules with a bounded external-origin summary.
- Whether a parent/child pipe or a bounded output file is the safer receipt channel on the current GitHub runner.

## 14. Next batch

**Batch 358 — PR0 Runtime Probe Result Schema, Event-to-Module Join and Alias Confirmation Decision Rules.**

- Define the exact join between cache-miss event, test-loader target, module origin and sys.modules object token.
- Specify the minimum evidence to confirm a duplicate module identity from one physical file.
- Define result receipt fields and event/path/module consistency invariants.
- Establish acceptance/rejection criteria for the first isolated runtime probe.
- Documentation-only; no runtime probe, test, parser, workflow, source or dependency changes.
