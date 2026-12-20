# Scientific reference oracle notes

This document records the external standards and published examples used by
`tests/test_scientific_reference_oracles.py`. These are deterministic regression
fixtures, not claims that a library is infallible or that every scientific model
assumption has been validated.

## Verified capabilities

| Engine capability | Independent reference / invariant | What the test establishes | What it does not establish |
|---|---|---|---|
| Biology `dna_translation` | NCBI genetic code table 1 (Standard) and table 2 (Vertebrate Mitochondrial) | The same coding-strand codons are translated differently where NCBI specifies a code difference; stop codons and amino-acid outputs match the NCBI tables | Correct organism, strand, reading frame, gene annotation, CDS identity, or biological function |
| Chemistry `molecule_analysis` | NIST Chemistry WebBook ethanol record; PubChem CID 702; RDKit canonical-SMILES documentation | Ethanol SMILES `CCO` yields formula C2H6O and average molecular mass near 46.0684 g/mol; equivalent SMILES `OCC` canonicalize to the same representation | Stereochemistry for unspecified structures, conformer quality, toxicology, reactivity, or correctness of arbitrary user-supplied structures |
| Chemistry `chemical_equilibrium` | Cantera's documented TP equilibrium procedure and `h2o2.yaml` mechanism | Output conserves H/O elemental inventories, mole fractions normalize, and the equilibrium state has small reversible-reaction net-progress residuals | Accuracy of the selected mechanism against experiment. Cantera explicitly describes `h2o2.yaml` as a basic illustrative gas mechanism; research use needs a suitable literature mechanism |
| Astronomy `celestial_coordinate_transform` | Astropy published ICRS-to-Galactic example | ICRS (10.68458°, 41.26917°) maps to Galactic (121.17424181°, -21.57288557°), and the inverse round-trip recovers the input | Proper motion, parallax, radial velocity, epoch-dependent effects, aberration, or solar-system ephemerides |
| Astronomy `tle_satellite_observation` | Frozen ISS TLE, observer, timestamp and published altitude/azimuth/range output in Skyfield's satellite documentation | The application adapter reproduces the documented topocentric observation for the exact archived example | Current ISS position or operational tracking accuracy. TLEs are time-sensitive and lose accuracy away from their epoch |
| Astronomy `kepler_orbital_period` | Newtonian two-body Kepler equation in SI units plus (T\propto a^{3/2}\) property | Period agrees with an independently evaluated SI expression and obeys cubic-root axis scaling | Perturbed multi-body orbits, eccentricity-dependent observation effects, or non-negligible orbiting-body mass |
| Physics `unit_conversion` | SI unit identity: 1 km = 1000 m and 1 h = 3600 s | 72 km/h converts to exactly 20 m/s and retains length/time dimensionality | Every alias, offset unit, uncertainty propagation, or domain-specific measurement convention |

## Primary references

- NCBI, *The Genetic Codes*: https://www.ncbi.nlm.nih.gov/datasets/docs/v2/data-processing/taxonomy-processing/genetic-codes/
- NIST Chemistry WebBook, Ethanol (CAS 64-17-5): https://webbook.nist.gov/cgi/cbook.cgi?ID=64175
- PubChem, Ethanol (CID 702): https://pubchem.ncbi.nlm.nih.gov/compound/702
- RDKit, *Getting Started with the RDKit in Python*: https://www.rdkit.org/docs/GettingStartedInPython.html
- Cantera, *Python Tutorial — Chemical Equilibrium*: https://www.cantera.org/stable/userguide/python-tutorial.html
- Cantera, *Example Input Files* (mechanism notes): https://www.cantera.org/stable/examples/input/index.html
- Astropy, *Astronomical Coordinate Systems*: https://docs.astropy.org/en/stable/coordinates/
- Skyfield, *Earth Satellites*: https://github.com/skyfielders/python-skyfield/blob/master/documentation/earth-satellites.rst

## Reproducibility and policy

- All test fixtures are frozen, documented reference examples; no network call occurs during test execution.
- Optional dependencies are installed in a dedicated CI job. The core API job remains free of heavy native astronomy/chemistry dependencies.
- If an optional library is absent locally, its corresponding test is skipped rather than replaced by a mock or fabricated result. CI's dedicated job must install the real package and run the test.
- A passing adapter test is evidence for the stated input fixture and invariants only. It is not blanket validation of all possible inputs, scientific models, datasets, or real-world predictions.

### Cantera result preservation note

The adapter now retains every strictly positive species mole fraction in its returned composition instead of dropping values at or below an arbitrary 1e-10 cutoff. Trace species can participate in elemental accounting and equilibrium rate balances; truncating them can make a reported composition differ from the solver's actual equilibrium state. The regression test reconstructs the returned composition with Cantera's mole-fraction setter (`TPX`), then checks the H:O elemental atom ratio and reversible net-rate residuals. Zero-valued species remain omitted.
