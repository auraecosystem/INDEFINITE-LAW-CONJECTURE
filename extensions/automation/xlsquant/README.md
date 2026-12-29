# .xlsquant — quantitative research workflow

**Status:** proposed domain workflow contract.

## Purpose
Represent quantitative finance and numerical research such as portfolio metrics, pricing experiments, risk estimation, and forecasting.

## Example
```yaml
format: aura.extension
format_version: "1.0"
kind: xlsquant
data: dataset:returns-v1
analysis:
  - {id: volatility, op: returns.annualized_volatility, frequency: daily}
assumptions: {annualization_days: 252}
outputs: [volatility.value]
```

## Evidence and safety
Record source timestamps, units, benchmark definitions, missing-data policy, uncertainty, and methodology. Results are research outputs, not guarantees or personalized investment advice.
