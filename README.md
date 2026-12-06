# Aralia Fault Trees

43 fault trees from the Aralia set, with and, or, at-least (k-of-n), not and xor gates. Each model is here as
OpenPSA MEF XML and as a nombrilo circuit. `manifest.json` describes each model's structure and gives the
probability of its top event and its number of minimal cut sets, with the method that computed each value.

This is dataset version 1.

## Layout

| Path | Contents |
|---|---|
| `openpsa.xml/<model>.xml` | the models, in the [OpenPSA Model Exchange Format](https://github.com/openpra-org/mef-schema/tree/e07600ab9738d0902ffd7dc12784c540ff416e7e): one fault tree per file, top event `r1` (the first `define-gate`), basic events with `float` probabilities |
| `nombrilo.circuit/<model>.safetensors` | the same Boolean functions as nombrilo circuits ([format](nombrilo.circuit/README.md)) |
| `manifest.json` | per model: files and their sha256, the top event, the structure, and the reference values; the methods behind them |
| `schema/manifest.schema.json` | the JSON Schema of `manifest.json` |
| `SHA256SUMS` | the sha256 of every model file |
| `tools/describe.py` | recomputes the computed parts of `manifest.json`, `SHA256SUMS` and the table below from the files |

## Summary

*Gates* counts gate nodes: every formula of every `define-gate`, nested ones included, so `<not><and/></not>` is
one not and one and. *null* is a gate with exactly one child, other than not, or a `define-gate` whose formula is a
single reference: it passes its child through. *xnor* counts `iff`. *Depth* is the number of gates on the longest
path from the top event to a basic event. A value marked * was not computed here (see below); — means there is no
value.

<!-- summary:start (tools/describe.py) -->
| # | model | basic events | gates | and | or | atleast | xor | not | nand | nor | xnor | null | depth | minimal cut sets | top-event probability |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | baobab1 | 61 | 84 | 16 | 59 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 46,188 | 1.01708E-04 |
| 2 | baobab2 | 32 | 40 | 5 | 29 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 4,805 | 7.13018E-04 |
| 3 | baobab3 | 80 | 107 | 46 | 61 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 24,386 | 2.24117E-03 |
| 4 | cea9601 | 186 | 201 | 69 | 94 | 8 | 0 | 30 | 0 | 0 | 0 | 0 | 10 | 130,281,976 | 1.48409E-03 |
| 5 | chinese | 25 | 36 | 13 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 392 | 1.17058E-03 |
| 6 | das9201 | 122 | 82 | 19 | 63 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 14,217 | 1.34237E-02 |
| 7 | das9202 | 49 | 36 | 10 | 26 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 27,778 | 1.01154E-02 |
| 8 | das9203 | 51 | 30 | 1 | 29 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 16,200 | 1.34880E-03 |
| 9 | das9204 | 53 | 30 | 12 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 16,704 | 2.16942E-11 |
| 10 | das9205 | 51 | 20 | 2 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 17,280 | 1.38408E-08 |
| 11 | das9206 | 121 | 112 | 21 | 91 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 19,518 | 2.29687E-01 |
| 12 | das9207 | 276 | 324 | 59 | 216 | 0 | 0 | 0 | 0 | 0 | 0 | 49 | 18 | 25,988 | 3.46696E-01 |
| 13 | das9208 | 103 | 145 | 33 | 112 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 8,060 | 1.30179E-02 |
| 14 | das9209 | 109 | 73 | 18 | 55 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 8.20E+10* | 1.05800E-13 |
| 15 | das9601 | 122 | 288 | 60 | 166 | 36 | 12 | 14 | 0 | 0 | 0 | 0 | 20 | 4,259 | 4.23440E-03 |
| 16 | das9701 | 267 | 3,218 | 1,738 | 488 | 0 | 0 | 992 | 0 | 0 | 0 | 0 | 50 | 26,299,506* | 7.44694E-02 |
| 17 | edf9201 | 183 | 132 | 12 | 119 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 12 | 579,720 | 3.24591E-01 |
| 18 | edf9202 | 458 | 435 | 45 | 388 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 95 | 130,112 | 7.81302E-01 |
| 19 | edf9203 | 362 | 475 | 117 | 358 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 20,807,446 | 5.99589E-01 |
| 20 | edf9204 | 323 | 375 | 106 | 268 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 33 | 32,580,630 | 5.25374E-01 |
| 21 | edf9205 | 165 | 142 | 30 | 112 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 21,308 | 2.09351E-01 |
| 22 | edf9206 | 240 | 362 | 126 | 234 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 43 | 7,159,688,704 | 8.61500E-12 |
| 23 | edfpa14b | 311 | 290 | 70 | 219 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 21 | 105,955,422 | 2.95620E-01 |
| 24 | edfpa14o | 311 | 173 | 42 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 10 | 105,927,244 | 2.97057E-01 |
| 25 | edfpa14p | 124 | 101 | 42 | 51 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 9 | 415,500 | 8.07059E-02 |
| 26 | edfpa14q | 311 | 194 | 55 | 127 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 12 | 105,950,670 | 2.95905E-01 |
| 27 | edfpa14r | 106 | 132 | 55 | 65 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 11 | 380,412 | 2.09977E-02 |
| 28 | edfpa15b | 283 | 249 | 61 | 187 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 20 | 2,910,473 | 3.62737E-01 |
| 29 | edfpa15o | 283 | 138 | 33 | 98 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 10 | 2,906,753 | 3.62956E-01 |
| 30 | edfpa15p | 100 | 80 | 33 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 9 | 27,870 | 7.36302E-02 |
| 31 | edfpa15q | 283 | 158 | 45 | 104 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 12 | 2,910,473 | 3.62737E-01 |
| 32 | edfpa15r | 88 | 110 | 45 | 56 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 11 | 26,549 | 1.89750E-02 |
| 33 | elf9601 | 145 | 242 | 97 | 145 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 87 | 151,348 | 9.66291E-02 |
| 34 | ftr10 | 175 | 94 | 26 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 305 | 4.48677E-01 |
| 35 | isp9601 | 143 | 104 | 25 | 78 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 276,785 | 5.71245E-02 |
| 36 | isp9602 | 116 | 122 | 26 | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 | 5,197,647 | 1.72447E-02 |
| 37 | isp9603 | 91 | 95 | 37 | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 | 3,434 | 3.23326E-03 |
| 38 | isp9604 | 215 | 132 | 38 | 94 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 746,574 | 1.42751E-01 |
| 39 | isp9605 | 32 | 40 | 8 | 26 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 5,630 | 1.37171E-05 |
| 40 | isp9606 | 89 | 41 | 14 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 1,776 | 5.43174E-02 |
| 41 | isp9607 | 74 | 65 | 23 | 42 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 150,436 | 9.49510E-07 |
| 42 | jbd9601 | 533 | 315 | 71 | 244 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 14,007 | 7.55091E-01 |
| 43 | nus9601 | 1,567 | 1,622 | 392 | 1,076 | 47 | 0 | 0 | 0 | 0 | 0 | 107 | 69 | — | 9.94453E-06* |
<!-- summary:end -->

## Reference values

**Top-event probability.** `reference.probability.value` in `manifest.json`, with 40 significant digits when exact;
the table rounds it to 6.

- *Exact* (42 models): a reduced ordered BDD of the top event, evaluated in rational arithmetic from the
  probabilities as written in the XML.
- *SCRAM's BDD* (`scram-cli --bdd --probability`, binary64), run as a cross-check. Where both finish, they agree to
  within 6e-16 relative, except das9601 (not and xor gates), where SCRAM's value is 8.8e-14 off.
- nus9601*: 9.94453321e-06, computed by Kirill Shumilov with [GANAK](https://github.com/meelgroup/ganak). Neither
  method here finished it.

**Minimal cut sets.** `reference.minimal_cut_sets`: the count and the number of cut sets of each order, from
SCRAM's BDD with no truncation (`--limit-order` set to the number of basic events). For cea9601, das9601 and
das9701, which have not or xor gates, these are SCRAM's minimal cut sets with negated basic events removed, not
prime implicants. SCRAM keeps the total in a 32-bit integer, which wraps for edf9206, so the count is the sum of
the per-order counts.

- das9209* and das9701*: no run finished in 60 minutes, so the values are the earlier README's. das9701's
  26,299,506 is its number of cut sets of order 20 or less (scram-cli's default `--limit-order`), which a run here
  reproduces; its full count is not known.
- nus9601 has no count.

**Methods.** `manifest.json` `methods` gives each method's tool, revision, command and limits: 90 s per model, 24
models at a time, 16 GiB of memory each; models left without a value then got 60 minutes and 100 GiB each.

**Corrections.** Each value's `previous` entries hold the values published before this manifest, with their
relative difference. Four earlier values were wrong:

- das9204's probability was given as 6.07651E-08; it is 2.16942E-11;
- edfpa15p's row repeated das9207's counts;
- jbd9601's cut set count repeated isp9607's (150,436); it is 14,007;
- edf9206's cut set count, 385,825,320, is its number of cut sets of order 20 or less; it has 7,159,688,704, up to
  order 40.

## Versioning

The model files never change. A changed model file, reference value or schema is a new dataset version.

## Checking the files

```bash
sha256sum -c SHA256SUMS                    # the model files are intact
python3 tools/describe.py --check          # manifest.json, SHA256SUMS and the table match the files
python3 tools/describe.py --write          # recompute them, after a hand edit to manifest.json
uvx check-jsonschema --schemafile schema/manifest.schema.json manifest.json
```

`describe.py` needs Python 3.10 or later and nothing else.
