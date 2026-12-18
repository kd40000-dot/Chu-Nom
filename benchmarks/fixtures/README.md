# Orthography v1.0 smoke fixture

The verse rows here are deliberately small **constructed test cases**, not a historical corpus, and include intentionally wrong alignments. They exercise exact reference, documented variant, alternate-edition-only, unresolved, and unconverted branches. The policy's separate contextual review cases are sourced from dictionaries and previous curated entries.

With the verified Alpha 9 artifact (SHA-256 `2fefcaa0e2a706a9d134370d4e8eadc5169fd3a90ae1a0fea08c0447efe7e1ef`), run from the root:

```sh
python benchmarks/audit_font.py --font /path/to/ChuNomReading-Regular.ttf --rules /path/to/generated/rules.json --input benchmarks/fixtures/orthography-smoke --output result.json
```

The expected historical counts are 2 exact, 4 documented alternate, 1 other-edition-only, 1 unresolved, 2 unconverted (10 scorable positions). The context review reports 12 preferred, 3 valid variant (15 target positions). These are tests of the scoring pipeline and selected contexts only; do not infer general accuracy.
