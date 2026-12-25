# 68 — Zero, Signed Zero, Time-Zero & Endpoint-Turn Semantics

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 65 — zero-boundary and signed-zero contract  
**Document ID:** MINDLOOM-KINEMATICS-ZERO-SEMANTICS-068  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — semantic contract proposed; D09 approval pending  
**Parent documents:** 00, 40, 55, 56, 59, 63, 64, 65, 66, 67  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Source inspected:** main/src/engines/physics_engine.py, SHA 532ac1668edc4c65babfef0f270a6125536a85d2  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Zero is not one single execution state. MindLoom must distinguish:

1. exact mathematical zero;
2. explicit negative-zero notation such as -0 or -0.0;
3. nonzero input that underflows to signed zero during float conversion;
4. exact arithmetic cancellation to zero;
5. nonzero exact result that underflows to signed zero;
6. nonzero subnormal result;
7. endpoint turn where final velocity is exactly zero;
8. zero elapsed time, where average velocity and average speed are undefined;
9. return-to-origin displacement zero despite nonzero path distance.

A source-level hazard is confirmed:

- float("-1e-10000") becomes -0.0 in Python binary64;
- -0.0 < 0 is False;
- the current Physics handler checks time_s < 0 only after float conversion;
- therefore a negative nonzero time token that underflows to -0.0 can bypass the negative-time check and be treated as zero.

This is separate from explicit -0, which is mathematically equal to zero. The original token must be parsed exactly before domain validation.

## 1. IEEE-754 signed-zero evidence

### R1 — IEEE 754-2019, §6.3 Sign bit

- Reference copy: https://rtrb.org/FileTransfer/IEEE%20754-2019.pdf
- Relevant text:
  - floating-point formats have distinct +0 and −0 representations;
  - the sign of zero is significant in some operations, such as division by zero, but not in others;
  - exact cancellation under round-to-nearest produces +0 under the standard's specified rule, while directed rounding can differ;
  - a nonzero exact result rounded to zero retains the sign of the exact result in the relevant operation rules.
- Use: distinguish representation sign from mathematical/physical direction.

### R2 — Python 3.12 math documentation

- URL: https://docs.python.org/3.12/library/math.html
- Findings:
  - math.copysign can observe the sign of -0.0 on platforms supporting signed zero;
  - math.frexp returns (0.0,0) for zero;
  - math.ulp(0.0) returns the smallest positive subnormal.
- Use: detect/retain signed-zero metadata at the binary-float boundary.

## 2. Source-level underflow bypass

Inspected source:
- main/src/engines/physics_engine.py;
- blob SHA 532ac1668edc4c65babfef0f270a6125536a85d2.

The handler:
1. converts time using float(value);
2. checks math.isfinite(time);
3. checks time < 0;
4. computes final velocity and displacement;
5. returns average velocity as displacement/time if time else None.

An isolated Python 3.13.5 notebook experiment showed:

- float("-0") -> -0.0;
- float("-0.0") -> -0.0;
- float("-1e-10000") -> -0.0;
- float("-1e-400") -> -0.0;
- for each, x < 0 is False.

The same behavior follows from binary64 conversion and comparison semantics in Python 3.12; the experiment is illustrative, not a production runtime benchmark.

Consequences:
- explicit -0 is a zero value with negative sign metadata;
- -1e-10000 is a negative nonzero decimal value that was lost during conversion;
- the current post-conversion check cannot distinguish these cases;
- a negative nonzero time token can therefore be accepted as zero at handler level.

The fix is not “check signbit and reject every -0.0”. The fix is to validate the original exact decimal/rational token before float conversion.

## 3. Required zero-state taxonomy

Candidate internal states:

| State | Meaning | Physical interpretation |
|---|---|---|
| EXACT_ZERO | Exact rational/decimal value is zero | Mathematical zero |
| EXPLICIT_SIGNED_ZERO | Raw token is -0 or -0.0 | Zero; preserve notation metadata |
| INPUT_UNDERFLOW_TO_ZERO | Raw token is nonzero but float becomes ±0.0 | Not zero; precision loss |
| EXACT_CANCELLATION_ZERO | Exact expression evaluates to zero | Mathematical zero from cancellation |
| ARITHMETIC_UNDERFLOW_TO_ZERO | Exact result is nonzero but float becomes ±0.0 | Not zero; output underflow |
| SUBNORMAL_NONZERO | Result is representable below minimum normal | Nonzero with reduced precision |
| TURN_AT_ENDPOINT | Final velocity exactly zero at T>0 after nonzero initial velocity | Reaches rest at interval endpoint |
| STARTS_FROM_REST | Initial velocity exactly zero and T>0 | No initial direction to reverse |
| ZERO_DURATION | T=0 | No elapsed interval |
| RETURN_TO_ORIGIN | Displacement zero but path distance positive | Motion occurred and returned to start |

These are distinct states and must not be collapsed to one float comparison.

## 4. Explicit negative zero versus negative underflow

### 4.1 Explicit -0 or -0.0

Exact mathematical value:
-0 = 0.

Candidate handling:
- accept as zero where zero is permitted;
- preserve raw_lexeme and sign-bit metadata;
- canonical exact value is rational zero;
- do not infer a physical negative direction from zero;
- learner display defaults to 0 with the unit, pending D09 approval.

### 4.2 Negative nonzero value that underflows

Example:
- raw time token: -1e-10000;
- exact sign: negative;
- binary64 conversion: -0.0.

Candidate handling:
- reject as negative time before float conversion, or
- retain exact rational input and route through an exact-capable path if the field permits such magnitude.

Do not accept it as zero. Do not silently normalize it.

### 4.3 Positive nonzero value that underflows

Example:
- raw acceleration token: 1e-10000;
- float conversion: +0.0.

Candidate handling:
- classify INPUT_UNDERFLOW_TO_ZERO;
- do not interpret as exact zero acceleration;
- exact arithmetic may continue if the domain/resource profile supports it;
- otherwise return a precise range/underflow status.

The same applies to negative velocity or acceleration.

## 5. Zero-time semantics

For T=0:

- final velocity v(T)=u;
- displacement s(T)=0;
- total path distance D=0;
- average velocity over the zero-duration interval is undefined;
- average speed over the zero-duration interval is undefined;
- reversal during the zero-duration interval is NOT_APPLICABLE;
- acceleration may still be a defined instantaneous parameter, but no interval motion has elapsed.

Do not return average velocity 0 merely because displacement is zero. The quotient is 0/0 and undefined.

If the time interval is [0,Tmax]:
- the average quantities are undefined at exactly T=0;
- for positive times approaching zero, average velocity tends to u;
- report an undefined-at-zero state plus a positive-time interval closure if needed.

## 6. Starts-from-rest semantics

For exact u=0 and T>0:

- if a>0, motion is in the positive direction;
- if a<0, motion is in the negative direction;
- if a=0, the object remains stationary;
- this is not a reversal because there was no initial nonzero direction.

Outputs:
- final velocity = aT;
- displacement = ½aT²;
- path distance = ½|a|T²;
- average velocity = ½aT;
- average speed = ½|a|T.

If the input u is a nonzero value that underflowed to zero, do not use STARTS_FROM_REST; use INPUT_UNDERFLOW_TO_ZERO.

## 7. Endpoint-turn semantics

For u≠0 and a of opposite sign, turning time is:

τ = −u/a.

Cases:
- T<τ: no reversal within the interval;
- T=τ: TURN_AT_ENDPOINT; final velocity exactly zero;
- T>τ: REVERSAL_WITHIN_INTERVAL.

At T=τ:
- final velocity is zero;
- displacement is the turning-point displacement;
- path distance equals |displacement|;
- average velocity is displacement/T;
- average speed is |displacement|/T;
- no post-turn segment exists inside the interval.

Do not label an endpoint rest as a completed reversal.

## 8. Return-to-origin semantics

A zero displacement does not imply no motion.

Example:
- u=10 m/s;
- a=−2 m/s²;
- T=10 s.

Then:
- final velocity = −10 m/s;
- displacement = 0 m;
- turning time = 5 s;
- path distance = 50 m;
- average velocity = 0 m/s;
- average speed = 5 m/s.

This is RETURN_TO_ORIGIN, not STATIONARY.

A stationary trajectory requires path distance = 0, not merely displacement = 0.

## 9. Canonical output fields

Candidate result metadata:

- exact_input_value;
- raw_lexeme;
- input_sign_bit_present;
- input_underflow_state;
- exact_output_value;
- float_output_value;
- output_zero_state;
- output_subnormal_state;
- signed_zero_diagnostic;
- initial_velocity_sign_state;
- final_velocity_sign_state;
- turning_time;
- reversal_status;
- displacement;
- path_distance;
- average_velocity_status;
- average_speed_status;
- elapsed_time_status.

The canonical mathematical value should not store a negative sign on exact zero. The original raw token and IEEE sign bit remain in evidence metadata.

## 10. Learner-facing display proposal

Interim proposal, not approved:
- exact zero: display 0 with unit;
- explicit -0: display 0, optionally explain that negative zero is still zero;
- nonzero underflow to zero: do not display plain 0; display a below-representation/range warning or exact scientific notation;
- subnormal nonzero: display scientific notation with an accuracy warning if needed;
- endpoint turn: say “the object reaches rest at the end of this interval”;
- starts from rest: say “the object begins at zero velocity and accelerates in the indicated direction”;
- return to origin: show zero displacement and nonzero path distance separately;
- zero duration: show average velocity/speed as undefined for zero elapsed time.

D09 owner approval is required before this becomes a UI rule.

## 11. Acceptance matrix

No tests were added or run. These are future requirements.

| ID | Input/scenario | Expected behavior |
|---|---|---|
| ZS-01 | raw -0 | EXACT_ZERO + explicit sign metadata |
| ZS-02 | raw -0.0 | EXACT_ZERO + explicit sign metadata |
| ZS-03 | raw -1e-10000 as time | Reject negative nonzero before float conversion |
| ZS-04 | raw +1e-10000 as acceleration | INPUT_UNDERFLOW_TO_ZERO, not exact zero |
| ZS-05 | raw -1e-10000 as velocity | Preserve negative exact value or block; never starts-from-rest |
| ZS-06 | exact cancellation to zero | EXACT_CANCELLATION_ZERO |
| ZS-07 | exact nonzero result rounds to -0.0 | ARITHMETIC_UNDERFLOW_TO_ZERO |
| ZS-08 | subnormal nonzero result | SUBNORMAL_NONZERO |
| ZS-09 | T=0,u≠0 | final velocity u; displacement/path distance zero; averages undefined |
| ZS-10 | T=0,u=0 | ZERO_DURATION, not average velocity 0 |
| ZS-11 | u=0,a>0,T>0 | STARTS_FROM_REST, positive direction |
| ZS-12 | u=0,a<0,T>0 | STARTS_FROM_REST, negative direction |
| ZS-13 | u=0,a=0,T>0 | stationary; average velocity/speed zero |
| ZS-14 | u>0,a<0,T=τ | TURN_AT_ENDPOINT, no reversal inside interval |
| ZS-15 | u>0,a<0,T>τ | REVERSAL_WITHIN_INTERVAL |
| ZS-16 | u=10,a=−2,T=10 | RETURN_TO_ORIGIN; displacement 0, path distance 50 |
| ZS-17 | negative zero output | Physical sign not inferred from IEEE sign bit |
| ZS-18 | interval includes endpoint turn | TURN_AT_ENDPOINT_POSSIBLE or interval status |

## 12. Recommendation

1. Validate the original exact token before float conversion.
2. Distinguish explicit -0 from nonzero-to-zero underflow.
3. Reject negative nonzero time even if binary conversion would produce -0.0.
4. Preserve signed-zero source metadata but canonicalize exact mathematical zero.
5. Keep zero-duration average quantities undefined.
6. Distinguish starts-from-rest, endpoint turn and reversal within the interval.
7. Distinguish zero displacement from zero path distance.
8. Never infer physical direction from IEEE signed zero alone.
9. Keep underflow and subnormal results visible in evidence states.
10. Obtain D09 owner approval before learner display behavior is finalized.

**D01 and D09 remain OPEN.** This batch exposes a source-level negative-time underflow bypass and defines a precise zero-state taxonomy; no implementation is approved.

## 13. Next research sequence

1. Reconcile zero states with the canonical release state machine and API schema.
2. Define input exponent/underflow policy before any float conversion.
3. Derive the final status mapping for endpoint turns and reversal uncertainty.
4. Define exact output serialization for rational zero, signed zero and subnormal values.
5. Prepare the owner decision brief for D01/D09.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.
