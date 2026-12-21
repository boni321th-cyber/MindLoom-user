# Cross-subject diagnostic runtime

## Research-derived constraints
Cognitive diagnosis and adaptive assessment research treats diagnoses as evidence-based
interpretations, not labels inferred from one wrong answer. Follow-up items should
discriminate between competing explanations. Assessment validation is a continuing
argument about the intended interpretation and use, not a one-time schema check.

References:
- Zhang, Liu & Ying (2023), Statistical Applications to Cognitive Diagnostic Testing,
  Annual Review of Statistics and Its Application, DOI: 10.1146/annurev-statistics-033021-111803.
- Liu, Ying & Zhang, A Rate Function Approach to Computerized Adaptive Testing
  for Cognitive Diagnosis, Psychometrika.
- Validation of educational assessments: a primer for simulation and beyond, PMC5806296.
- PostgreSQL 18 documentation, Row Security Policies.

## Runtime contract
- All 25 engines expose live capability contracts, including required input fields.
  Engines contain no fixed topics, chapters, misconception catalogues or probes.
- The configured AI provider may propose competing hypotheses and novel probes.
  Proposals must target registered capabilities and satisfy exact input contracts.
- AI output is untrusted. Only capabilities explicitly marked diagnostic_safe in the live manifest may be executed. At present this enables the shared reviewed-source query capability; domain computation capabilities require explicit safety review before use.
- A separate DiagnosticOracleRegistry validator must explicitly verify a result
  before it is labelled independently validated. Engine execution alone is not
  independent validation; no model self-grading fallback is permitted.
- Missing oracle coverage remains unverified. This change adds the cross-subject
  runtime/oracle contract, not 25 completed domain oracle implementations.

## Persistence and security
Migration 20261221000000_mindloom_diagnostic_evidence.sql adds append-only JSONB
evidence with student/session/question ownership, subject/capability provenance,
version, evidence type and validation status. RLS is enabled; anon/authenticated
direct privileges are revoked; only server-side service_role can access it.
UPDATE/DELETE are blocked. Student reads must use an authenticated API filtered
by the verified Auth user id.

## Verification boundary
Tests cover required-field enforcement, safe failure without an oracle, and
successful validation only after an explicitly registered oracle returns a
positive verdict. They do not establish scientific accuracy across all domains.
Each subject/capability still needs independently sourced reference implementations,
provenance, adversarial tests and measured error rates before diagnosis is used
for consequential learner decisions.
