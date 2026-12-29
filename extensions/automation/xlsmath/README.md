# .xlsmath — mathematics workflow

**Status:** proposed domain workflow contract.

## Purpose
Represent symbolic/numeric algebra, calculus, linear algebra, numerical analysis, and proof-checking tasks.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: xlsmath
engine: sympy
operations:
  - {id: determinant, op: matrix.det, matrix: [[1, 2], [3, 4]]}
outputs: [determinant.value]
```

## Evidence
Record exact versus floating-point arithmetic, units, assumptions, precision, solver version, and proof-checking status. A computed answer is not automatically a proof.
