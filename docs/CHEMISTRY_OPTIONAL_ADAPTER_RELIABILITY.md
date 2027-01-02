# Chemistry Optional Adapter Reliability

## Reaction balancing fallback contract

ChemPy is the preferred optional adapter for reaction balancing. A successful import does not guarantee that the installed adapter can execute correctly in every supported environment.

When ChemPy is absent, MindLoom uses its bounded SymPy stoichiometric-matrix solver. When ChemPy is present but raises an unexpected runtime exception, MindLoom also falls back to that solver and reports:

- `tool: MindLoom stoichiometric matrix solver (SymPy fallback)`
- `adapter_fallback: chempy_runtime_error`
- `adapter_error_type: <exception class>`

The original input validation errors remain failures; the fallback does not turn invalid formulas or impossible reactions into successful results.

## Acceptance checks

- The balanced output conserves each element.
- The selected implementation is identified in the response.
- A runtime failure in the optional ChemPy adapter does not disable reaction balancing when SymPy is available.
- Tests exercise the fallback with a deliberately failing adapter, without requiring ChemPy to be installed.
