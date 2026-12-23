# Forward rate consistency check

Discount factors and quoted forward rates are often sourced from different components of a pricing pipeline. A round trip exposes when the numbers or compounding conventions disagree: infer the interval rates from the factors, reconstruct the factors, then compare the observed quote.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python forward_rate_consistency.py example.json
```

The sample uses discount factors 1.00 at year 0, 0.95 at year 1 and 0.85 at year 3, with annual-effective quotes and a 2 bp tolerance. The reconstructed factors are exactly 0.95 and 0.85 at the reported precision.

| Interval | Implied forward | Observed | Observed minus implied |
|---|---:|---:|---:|
| 0–1Y | 5.263158% | 5.26% | -0.315789 bp |
| 1–3Y | 5.718828% | 5.70% | -1.882797 bp |

Both fall within tolerance; `mismatch_intervals` is an empty list.

## Conventions and limits

Times must strictly increase; discount factors are positive (and exactly one at time zero). With `r = DF(start)/DF(end)` and interval length `t`, continuous forward is `log(r)/t`, simple forward `(r-1)/t`, and annual-effective forward `r^(1/t)-1`. Increasing discount factors are permitted for negative rates. Observed forward quotes are optional and tolerance is in basis points. The model does not build the curve, choose day counts or assure executable market arbitrage conditions.

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
