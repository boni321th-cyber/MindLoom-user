# Authentication, Proxy Identity & Shared Rate-Limit Ordering Audit

**Document ID:** MINDLOOM-ARCH-RATELIMIT-240  
**Research batch:** 235  
**Status:** IN_RESEARCH / DRAFT — source and proxy-header audit only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** api/index.py authentication, src/api_rate_limit.py, shared Supabase RPC/migration, Vercel request headers.

## 1. Executive finding

MindLoom has a shared Supabase-backed fixed-window rate limiter that works across serverless instances, defaults to fail-closed mode, and separates guest IP buckets from authenticated user buckets. The SQL function is service-role-only and uses an atomic upsert.

But the current request order leaves an abuse gap:
- authenticated routes call Supabase Auth to validate the bearer token before applying the per-user rate limit;
- invalid Authorization headers cause a Supabase Auth call and return 401 without consuming a rate-limit bucket;
- guest lesson requests are IP-limited, but requests with invalid Authorization do not fall back to guest and are not currently limited by that guest bucket;
- voice and assessment routes also authenticate before per-user rate-limit checks.

Thus an attacker can send repeated invalid bearer tokens to create unmetered Supabase Auth traffic, subject only to upstream Vercel/platform controls. The API needs a coarse pre-auth admission/rate limit, then the existing per-user limit after successful authentication.

The current trusted proxy hop default of 1 is consistent with Vercel's documented default behavior: Vercel overwrites X-Forwarded-For and sets it to the public client IP. This must be revalidated if a proxy is placed in front of Vercel or the backend moves to another host.

## 2. Existing rate-limit design

### 2.1 Limit profiles
- Authenticated lesson: default 6/minute and 100/day.
- Guest lesson: default 3/minute and 20/day.
- Authenticated voice: default 30/minute and 300/day.
- Guest voice profile exists in helper code, but voice endpoint is account-only.
- Assessment: default 30-second cooldown and 20/day.

Environment values are bounded by _int_env; invalid values fall back to defaults and configured values are clamped.

### 2.2 Shared storage
- Counters are stored in public.api_rate_limits.
- RLS is enabled; anon/authenticated have no table privileges; service_role has table access.
- consume_rate_limit is SECURITY INVOKER with fixed search_path and is executable only by service_role.
- Atomic INSERT ... ON CONFLICT DO UPDATE increments hits for each bucket/window.
- Expired rows are probabilistically cleaned on a subset of calls.
- The API invokes the RPC using the Supabase service-role key from server-side environment.

### 2.3 Failure modes
rate_limit_mode supports:
- enforce (default; fails closed);
- fail_open (allow if store is unavailable);
- off.

The default is safe, but there is no source-level production guard preventing a misconfigured production environment from setting fail_open or off. Production configuration should explicitly assert enforce and alert if not.

## 3. Authentication/rate-limit order

### Current lesson route
1. FastAPI parses and validates LessonRequest body.
2. If Authorization header is absent, request is guest.
3. If Authorization header exists, _authenticated_user calls Supabase /auth/v1/user.
4. If auth succeeds, rate-limit bucket is user ID.
5. If no Authorization header, guest IP bucket is derived and rate-limited.
6. AI lesson generation runs.

An invalid supplied token returns 401 before any rate-limit bucket is consumed. This correctly prevents invalid token fallback to guest, but leaves invalid-auth traffic unmetered at the application layer.

### Current voice and assessment routes
- Voice is account-only; _authenticated_voice_user authenticates then applies per-user voice limits.
- Assessment authenticates then applies per-user assessment limits.
- Invalid bearer tokens are not counted against a pre-auth IP bucket.

## 4. Proxy identity audit

src/api_rate_limit.py:
- reads X-Forwarded-For and request.client.host;
- defaults MINDLOOM_TRUSTED_PROXY_HOPS to 1;
- chooses the Nth value from the right of X-Forwarded-For;
- normalizes IPv4/IPv6;
- groups IPv6 addresses by /64;
- maps IPv4-mapped IPv6 to IPv4;
- returns "unknown" if no candidate parses;
- guest_bucket stores a truncated SHA-256 digest of the normalized address.

Vercel's official request-header documentation states that x-forwarded-for is the public IP address of the client and that Vercel overwrites the header to prevent IP spoofing. It also documents x-real-ip and x-vercel-forwarded-for. Source: https://vercel.com/docs/headers/request-headers.

Therefore, with the current Vercel default deployment and no extra proxy, one trusted forwarded client-IP value and trusted_proxy_hops=1 is consistent with the platform contract.

If a custom proxy is placed in front of Vercel, Vercel documents that the public IP may become the proxy IP; custom Trusted Proxy support is Enterprise-only. Source: https://vercel.com/kb/guide/can-i-use-a-proxy-on-top-of-my-vercel-deployment.

Do not trust X-Forwarded-For merely because it exists. MDN warns that security use requires values added by known trusted proxies; client-controlled leftmost entries must not be trusted. Source: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For.

## 5. Specific risks and corrections

### 5.1 Invalid bearer token requests are not rate-limited
Add a coarse pre-auth bucket before calling Supabase Auth:
- use Vercel-overwritten client IP on the current Vercel deployment;
- use a separate bucket namespace such as auth_attempt:ip:<keyed-hash>;
- apply a generous burst/short-window limit to reduce NAT collateral;
- after successful authentication, apply the existing per-user lesson/voice/assessment limits;
- invalid/malformed bearer attempts still consume the pre-auth bucket;
- missing Authorization on guest lesson follows guest policy;
- do not silently treat an invalid bearer token as guest.

This pre-auth limit is still a server-side Supabase RPC and therefore not a true edge/WAF shield. If available, use an upstream edge limit as a first layer; do not assume account-plan availability.

### 5.2 Pre-parse order
The pre-auth IP admission cannot run inside the endpoint after FastAPI parses the body. It must run in middleware or an outer ASGI route wrapper after the raw body cap and before Pydantic body parsing/auth. The order is:
1. body-size cap;
2. trusted proxy IP resolution;
3. coarse IP pre-auth limit;
4. strict JSON parse/model validation;
5. authentication;
6. per-user rate limit;
7. AI/provider/database work.

If the chosen middleware cannot safely inspect headers before body parsing, use an outer ASGI wrapper. Do not read an unbounded body just to rate-limit.

### 5.3 Vercel proxy configuration
- Keep Vercel direct-origin path where possible.
- If another proxy is added, verify the exact forwarded headers and trust chain.
- Do not set MINDLOOM_TRUSTED_PROXY_HOPS based on assumption.
- Use Vercel's verified x-forwarded-for contract for the current deployment; record runtime host and proxy chain in configuration.
- Local development should set trusted proxy hops to 0 unless a local trusted proxy is actually present.
- If the selected forwarded IP is invalid, fallback policy must be explicit; do not collapse all invalid header values into one shared "unknown" bucket without alerting.

### 5.4 Hashing and privacy
guest_bucket uses unsalted SHA-256 of the IP address, truncated to 128 bits. This avoids storing the literal IP, but it is deterministic pseudonymization, not anonymization; common IPv4 addresses can be enumerated offline.

user_bucket stores the raw user UUID in the bucket string. The table is service-role-only, but the identifier remains linkable.

Recommended:
- use HMAC-SHA-256 with a dedicated server-side rate-limit pseudonymization key for IP and user identifiers;
- include a key version in the bucket prefix;
- rotate keys with a planned overlap window or accept that rotation resets active rate-limit buckets;
- do not reuse Supabase service-role key as the HMAC key;
- retain only the minimum window history and keep the 8-day cleanup bound;
- document that rate-limit pseudonyms are personal-data-adjacent operational identifiers.

### 5.5 Fixed-window burst behavior
Fixed-window counters are simple and atomic, but allow boundary bursts: a caller can spend a full window quota just before a boundary and another immediately after. If this is material, evaluate token bucket or sliding window only after measuring current abuse/traffic. Do not add a more complex algorithm without evidence.

### 5.6 Production mode guard
- production must require MINDLOOM_RATE_LIMIT_MODE=enforce;
- startup/health check should report the effective mode without revealing secrets;
- off/fail_open should be rejected in production unless a time-limited incident override is authorized and audited;
- rate-limit store outage should fail closed with a stable 503, as current default does;
- alert on rate-limit RPC failures and abnormal "unknown" IP bucket share.

## 6. Required tests

### Proxy/IP
- Vercel single client IP header;
- no forwarded header uses peer;
- malformed header;
- duplicate/multiple header behavior;
- IPv4 with port;
- IPv6 and IPv4-mapped IPv6;
- IPv6 /64 grouping;
- spoofed client-supplied XFF fixture behind Vercel contract;
- trusted proxy hops 0 and 1;
- invalid IP fallback and unknown bucket monitoring;
- custom proxy chain must not be assumed without explicit test.

### Auth ordering
- missing Authorization → guest bucket;
- valid Authorization → pre-auth IP bucket then user bucket;
- invalid Authorization → pre-auth IP bucket consumed, then 401;
- malformed Authorization → pre-auth bucket consumed, then 401;
- invalid token never falls back to guest;
- repeated invalid tokens are throttled before Supabase Auth calls;
- successful auth per-user rate limit is still enforced;
- rate-limit store outage fails closed;
- fail_open/off rejected in production.

### Shared store
- atomic concurrent calls never exceed configured allowed count;
- bucket/window key boundaries;
- cleanup does not delete active windows;
- service_role only can execute RPC;
- anon/authenticated cannot read or mutate api_rate_limits;
- no raw IP or bearer token appears in bucket.

## 7. Recommended admission architecture

Two-layer rate control:
- **Pre-auth/IP admission:** coarse, low-cost, protects Supabase Auth and body parsing; based on verified proxy identity.
- **Post-auth/user admission:** current per-user lesson/voice/assessment quotas.
- **Guest admission:** current guest IP quota for requests without Authorization.
- **Provider budget admission:** separate per-provider/model/token budget and concurrency limits before LLM/TTS calls.

Keep these separate. A per-user quota does not protect auth lookup; an IP quota does not provide fair per-user allocation; provider budget does not protect ingress parsing.

## 8. Acceptance criteria

- Trusted proxy chain matches the actual Vercel deployment configuration.
- IP resolution uses only Vercel-overwritten or explicitly trusted values.
- Invalid bearer requests are throttled before Supabase Auth.
- Valid user requests retain per-user limits.
- Guest behavior and no-fallback security remain intact.
- Rate-limit storage stays shared across serverless instances.
- Production cannot silently run rate_limit_mode=off/fail_open.
- IP/user bucket identifiers are keyed pseudonyms with documented retention.
- Fixed-window burst semantics are understood and accepted or replaced based on evidence.
- Body-size limit runs before IP/auth/rate-limit/JSON parsing.
- Provider token/concurrency budget is separate from HTTP request quota.

## 9. Status and next work

- Source audit: completed for rate-limit helpers, API auth/order and SQL RPC.
- Vercel header contract: official documentation reviewed; current one-proxy setting is plausible but not live-tested.
- Live Vercel request headers: not inspected.
- Live Supabase RPC/RLS state: not queried.
- No code/test/SQL/dependency/CI/deployment change.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 236 — audit provider budget, retry/circuit-breaker and concurrency admission across Groq/Google/TTS, ensuring a valid request cannot multiply provider cost through retries or parallel execution. No implementation before owner approval.
