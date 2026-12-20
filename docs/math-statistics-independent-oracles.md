# Mathematics and Statistics independent oracle notes

The following tests exercise real subject-engine capability entry points. Expected
values are calculated from elementary identities, not from a second call to the
same library operation under test.

## Mathematics

| Capability | Independent oracle | Boundaries |
|---|---|---|
| `linear_algebra` | 2x2 determinant (ad-bc), closed-form inverse, direct substitution into (Ax=b), and diagonal-matrix eigenvalues checked against trace/determinant identities | Fixtures prove these operations on exact small matrices; they do not establish conditioning or stability for all allowed matrices |
| `numerical_ode` | Closed-form solution (y(t)=e^t) for (y'=y, y(0)=1), checked at every returned sample | Numerical tolerance is (2\times10^{-8}); this does not validate stiff systems, discontinuities, event handling, or arbitrary RHS functions |
| `symbolic_calculus` | Elementary derivative and antiderivative identities, (lim_{x\to0}\sin(x)/x=1), (int_0^3x^2dx=9), and exact Maclaurin coefficients of (e^x) | Covers the named operations and fixture expressions only; symbolic simplification equivalence for all expressions is not proved |

## Statistics

| Capability | Independent oracle | Boundaries |
|---|---|---|
| `descriptive_statistics` | Hand-calculated mean, median, mode, range, population/sample variance, standard deviations and the explicitly declared ((n-1)p) quartile interpolation | Quartiles are method-dependent; output states its convention. This does not establish every quantile convention |
| `frequency_table` | Exact category counts, total-count conservation, relative-frequency sum equal to one | Ungrouped numeric values only; does not verify grouped/class-interval binning |
| `pearson_correlation` | Centered cross-product covariance and invariance under positive affine transformations | Perfect positive linear fixture; not a test of causal inference, outlier robustness or every numerical scale |
| `one_sample_t_test` | For (n=2), sample [0,2], null mean 0: hand-derived (t=1), (df=1), and exact Cauchy/Student-t tail (p=1-2\arctan(1)/\pi=0.5) | Validates a two-sided df=1 reference case; one-sided alternatives, other degrees of freedom and CI quantiles need additional fixtures |
| `ordinary_least_squares` | Hand-constructed orthogonal residuals; checks normal equations (sum e_i=0), (sum x_ie_i=0), known intercept/slope, SSE and residual standard error | One-predictor full-rank OLS fixture; does not validate heteroscedasticity, robust covariance, multicollinearity or causal interpretation |

## CI execution

`tests/test_math_statistics_independent_oracles.py` is run by standard unittest
discovery. The dedicated scientific-reference job installs the optional
`statsmodels` dependency so the OLS oracle executes there; a local environment
without statsmodels skips only that OLS case. SymPy and SciPy are installed from
`requirements-optional/science-core.txt` in that job.

A passing oracle establishes agreement for the documented fixtures and
mathematical properties only. It is not a blanket accuracy certification of all
manifest capabilities, inputs, numerical edge cases, or model assumptions.

## Defects found while adding the oracles

- The symbolic-calculus expression allowlist contained an invalid regular-expression character range (the hyphen was not escaped). Every expression reaching that parser could raise `re.error`; the subject engine exposed it as an execution error. The hyphen is now escaped, and the derivative fixture deliberately includes subtraction so this parser path remains covered.
- The OLS implementation referenced an undefined `_number` helper while converting predictor values. It now reuses the existing finite numeric-list validator for each predictor row, preserving the same finite-number and boolean rejection contract. The independent normal-equation fixture exercises the production capability and would fail on the previous NameError.

- The first OLS oracle run then exposed a second undefined name in the residual-standard-error diagnostic (`math.sqrt` was used although only `sqrt` was imported). The implementation now calls the imported function. The independent OLS test checks this diagnostic against (√(10/3)), so this path cannot silently remain untested.

- The OLS output finite-value guard also referenced `math.isfinite` without importing the `math` module. It now uses the already imported `isfinite` function. Together, the OLS oracle caught three separate undefined-name defects in one previously unverified path.

The linear-system oracle additionally asks Z3's SMT solver to find the exact real-valued solution and then proves that no distinct solution satisfies the same equations (`unsat` after excluding the known solution). Z3 is used only for this formal uniqueness cross-check; it is not forced into capabilities where an independent closed-form or statistical reference is more appropriate. The optional Z3 sub-check runs in CI because `requirements-optional/science-core.txt` installs `z3-solver`; it is skipped locally if that optional package is absent.
