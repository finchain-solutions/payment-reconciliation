# payment-reconciliation

[![tests](https://github.com/finchain-solutions/payment-reconciliation/actions/workflows/tests.yml/badge.svg)](https://github.com/finchain-solutions/payment-reconciliation/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)
![license](https://img.shields.io/badge/license-MIT-green)

A tiny, dependency-free tool that matches your ledger against a payment provider's settlement file and lists every difference.

```
python reconcile.py ledger.csv settlement.csv
```

Both files have the columns `reference,amount,currency`. An optional third argument is a tolerance, for example `0.01`.

Try it on the files in `examples/`:

```
$ python reconcile.py examples/ledger.csv examples/settlement.csv
matched: 1, breaks: 5
  amount                 ord-1002  ledger 480.00, settlement 475.20 EUR
  currency               ord-1004  ledger GBP, settlement EUR
  duplicate              ord-1005  2 rows in settlement
  missing_in_ledger      ord-9999  10.00 EUR
  missing_in_settlement  ord-1003  92.40 EUR
```

| Exit code | Meaning |
|---|---|
| `0` | Everything matches |
| `1` | There are breaks |
| `2` | A file could not be read, so nothing was compared |

A scheduled job can tell a real difference from a broken file.

It reports:

- payments you recorded that the provider did not settle
- provider rows you never recorded
- amount and currency differences
- duplicated references, which are never silently matched

Amounts use `Decimal`, never floating point.

## Tests

```
python -m unittest -v
```

## Production notes

Real reconciliation also needs fees, FX, refunds, chargebacks and a queue of unresolved breaks with owners.

## Background

[Payment reconciliation: how to match your ledger with settlement files](https://finchain-solutions.com/en/insights/payment-reconciliation-ledger-settlement/) · [Reconciliation glossary entry](https://finchain-solutions.com/en/glossary/reconciliation/)

Built by [FinChain Solutions](https://finchain-solutions.com/en/). MIT licence. Example code: review it against your own requirements before you use it with real money.
