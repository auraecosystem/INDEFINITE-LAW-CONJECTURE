# .R — R source code

**Status:** proposed Aura integration contract; source syntax is standard R.

## Purpose
Use the conventional R language for statistical computing, data analysis, visualization, and reproducible research. Uppercase `.R` is retained for compatibility with common R tooling; it is not a proprietary rules language.

## Example
```r
score <- function(gain, cost) {
  stopifnot(cost > 0)
  gain / cost
}
print(score(2, 1))
```

## Runtime
Run through an explicitly configured R runtime. Declare package versions in a lockfile. An Aura host must not execute an R file merely because it was registered.

## Safety
Run with restricted filesystem/network permissions and resource limits. Treat package installation and sourced files as code execution.
