# 48 — FastAPI Request Body Limit Feature & Dependency Compatibility Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Request-Body-Limit Framework Compatibility  
**Document ID:** MINDLOOM-FASTAPI-BODY-LIMIT-048  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official documentation/release-note review; no dependency or runtime change  
**Parent documents:** 00–47, especially 36 and 47  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** verify the official FastAPI request-body byte-limit feature, its minimum version, and safe route-level application to MindLoom's lesson, chat and voice endpoints.  
**Change type:** Documentation only. No application code, dependency, test, database, merge or deployment changed.

---

## 0. Executive finding

The earlier payload audit correctly found no request-body byte cap in the current API source. The official FastAPI request-body-limit feature now exists, but its version requirement matters:

- Current requirements.txt declares fastapi>=0.115.0.
- The FastAPI release notes identify configurable request-body size limits as a feature added in FastAPI 0.164.0 (2026-11-18).
- Therefore the current lower bound does not guarantee that max_body_size is available in every permitted environment.
- The repository has no exact resolved-version evidence in this audit, and no Render runtime inspection was performed.

**Recommendation:** use FastAPI's native max_body_size only after the exact local/CI/Render resolved version is confirmed to be 0.164.0 or newer and the request-body integration tests pass. Otherwise use a separately reviewed, tested ASGI-level or ingress limit. Do not assume that merely passing a Starlette option to an older FastAPI version enforces the limit.

---

## 1. Repository evidence

requirements.txt blob SHA: 90fda6a87ec984f543e9f3d4bb28be4e973110d3.

Declared lines:
- fastapi>=0.115.0
- pydantic>=2.9.0

The lower bound is not a pin. Without a lock/resolved environment record, it does not prove which FastAPI version runs in Render or CI.

Current api/index.py:
- constructs FastAPI(title="MindLoom API", version="1.2.0") without max_body_size;
- configures CORS middleware only;
- lesson/chat/voice route decorators do not specify route-level body limits in the inspected source.

No application-level request-byte cap was identified.

---

## 2. Official FastAPI feature evidence

FastAPI's official release notes list configurable request-body size limits under version 0.164.0, dated 2026-11-18.

The current official Request Body Limits documentation states:
- max_body_size can be set at FastAPI app, APIRouter or individual path-operation level;
- it limits the entire request body, not only one Pydantic field;
- it counts bytes read even when the request is sent in chunks without Content-Length;
- if the limit is exceeded before the response starts, FastAPI returns HTTP 413;
- None inherits an enclosing limit or leaves the body unlimited if no limit is configured;
- middleware that reads the body before route selection is subject to the app-level limit.

Official references:
- FastAPI release notes: https://fastapi.tiangolo.com/release-notes/
- FastAPI request body limits: https://fastapi.tiangolo.com/advanced/request-body-limits/
- FastAPI reference: https://fastapi.tiangolo.com/reference/fastapi/

The feature should not be assumed available at the repository's declared minimum version. Confirm the actual installed package and the API signature in the deployment environment.

---

## 3. Candidate route configuration

The following is a design proposal, not code:

| Scope | Candidate limit | Reason |
|---|---:|---|
| FastAPI application default | 16 MiB | Must accommodate the largest legitimate voice route |
| POST /api/lesson | 64 KiB | Small JSON question/subject/level payload |
| POST /api/chat | Separate measured limit | Do not assume lesson and chat payload shapes are identical |
| POST /api/lesson/voice | 16 MiB | Existing decoded audio cap is 10 MiB; base64 adds about one-third |

The app-level default must be large enough for voice if route-specific limits are used. The lesson route can override it with a smaller limit. A body-consuming middleware that runs before route selection would use the application-level cap, so middleware ordering and body reads must be reviewed.

These limits remain provisional pending Bengali/English fixtures and real request-size measurements.

---

## 4. Compatibility gate

Before using max_body_size:
1. Capture exact FastAPI and Starlette versions from the same resolved environment used by CI and Render.
2. Confirm FastAPI 0.164.0+ or a later verified version is installed.
3. Inspect the installed FastAPI signature for application and route max_body_size support.
4. Confirm the feature is actually enforced by FastAPI, not merely accepted as an unused extra keyword.
5. Run a request just below and just above the limit.
6. Test chunked transfer without Content-Length.
7. Test route-level override: small lesson body and larger voice body.
8. Verify 413 is returned before Pydantic validation/AI generation.
9. Verify the CORS/preflight and legitimate browser clients still work.
10. Record the version, test result and deployment image digest.

If the installed FastAPI version is below the feature version, do not rely on the constructor/route parameter. Choose a custom ASGI body-counting middleware or verified ingress/proxy limit. Content-Length alone is only an early-rejection hint; it is not sufficient for chunked requests.

---

## 5. Required tests

- app-level default body limit;
- lesson route smaller override;
- voice route larger override;
- request exactly at the accepted boundary;
- request one byte over the boundary;
- chunked body with no Content-Length;
- oversized body rejected before Pydantic parsing;
- oversized body rejected before QuestionRouter/AIEngine invocation;
- valid 6,000-character Bengali and English question;
- base64 voice request at the 10 MiB decoded boundary;
- route-level override does not accidentally inherit the small lesson limit;
- exact FastAPI version feature compatibility test;
- CI and Render dependency parity.

No test was created or run in this batch.

---

## 6. Operational and security implications

- Request byte caps bound JSON parsing and request-buffer memory earlier than Pydantic field limits.
- Per-field character caps remain necessary; body cap does not validate field semantics.
- Voice requires a larger route limit than lesson/chat; a single small global cap would break legitimate audio.
- The body limit does not bound model output or response serialization; those need separate limits.
- A request cap does not replace rate limiting, concurrency budgets or provider spend limits.
- A reverse proxy cap can be a useful outer boundary, but the application must still enforce/verify its own route contract.
- Do not add a new dependency solely for this feature if the resolved FastAPI version already supports it.

---

## 7. Decision

**Preferred path:** if Render/CI resolve FastAPI 0.164.0+ and the feature tests pass, use native FastAPI max_body_size at app and route levels. Otherwise choose a tested ASGI/ingress implementation. Do not bump the minimum dependency version without first confirming the resolved deployment stack and compatibility.

No dependency was changed. No body limit was implemented.

---

## 8. Audit limitations and next batch

- No live Render environment was inspected.
- No FastAPI version was imported from the deployed runtime.
- No request-size test was run.
- No ASGI middleware or route configuration was added.
- Candidate budgets remain unmeasured.

**Next batch:** perform the final integration/approval consistency pass: reconcile this version gate with the owner approval brief, ensure payload limits remain provisional, and produce the single current pre-implementation checklist. Keep code, merge and deployment separate.

**Conclusion:** the framework feature exists in current FastAPI, but the repository's declared lower bound does not guarantee it. Exact dependency resolution and route-specific tests are mandatory before adopting it.
