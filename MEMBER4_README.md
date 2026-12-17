# Member 4 — ECLAT and performance evaluation

## Start here (Windows PowerShell)
Open the integrated project folder in VS Code. Run these commands in its terminal:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-member4.txt
python src/run_eclat.py
python -m unittest discover -s tests -v
python src/benchmark_member4.py --backend member3 --repeats 3
```

The standalone ECLAT script needs only Python standard library, so it can run even before installing dependencies. No PostgreSQL connection is required for these tasks: the exported Member 3 transactions and catalog are already included. If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` or call `.\.venv\Scripts\python.exe` instead of `python`.

The default benchmarking backend uses the existing `run_apriori` and `run_fpgrowth` functions from Member 3. It writes results to `results/member4/member3/`. Use these locally measured numbers for your final presentation and paper if the project requires the exact original implementations. If an older `mlxtend`/pandas combination is installed, use a fresh environment. No existing Member 1–3 files were modified.

## Alternative reproducible benchmark

```powershell
python src/benchmark_member4.py --backend native --repeats 3
```

The earlier optional `results/member4/native/` were measured on the full dataset in the assistant's Linux environment using independent Apriori (NumPy Boolean scans), FP-Growth (weighted Python FP-tree) and ECLAT (Python TID sets) implementations. This fallback was necessary because `mlxtend` was unavailable and installation was blocked. They are actual measured results, **not** performance measurements of Member 3's mlxtend code. The default backend was successfully executed on Windows using the original Member 3 implementations. Its outputs must not be confused with the native results. Use the verified results in `results/member4/member3/` for reporting performance of the original implementations. All algorithms use the same encounter baskets and four support thresholds. Rule generation is shared, separately from mining, and uses exact integer counts for confidence filtering. No lift filtering is applied.

## Output files
- `benchmark_runs.csv`: 36 individual timed runs, RSS baselines and sampled peaks.
- `benchmark_summary.csv`: medians, minimum/maximum time, itemset counts.
- `threshold_comparison.csv`: all 16 support-confidence combinations and exact agreement checks.
- `archived_baseline_validation.csv`: comparison against actual Member 3 itemset and rule exports at 5%/60%.
- `eclat_itemsets.csv`, `eclat_rules.csv`: baseline clinical results with item descriptions.
- `figures/`: four chart images, labeled by backend where performance differs.
- `environment.json`: environment and transaction checksum.

## Methodological details
One basket is an encounter with at least one observed clinical item. Duplicate items in a basket are removed; 51,347 baskets and 542 unique items. This differs from the full 61,459 raw encounter rows; the exported transaction population is used consistently. There are 177,461 item occurrences after within-basket deduplication. A frequent itemset must occur at least ceil(min_support × 51,347) times. ECLAT builds vertical TID sets and traverses lexicographically ordered prefixes with recursive intersections and support pruning. Rule support = count(A ∪ B)/N; confidence = count(A ∪ B)/count(A); lift = confidence/(count(B)/N).

For performance, each run starts in a fresh child process, loads the same transaction export before measuring, and includes construction of the representation needed by the algorithm. CSV reading, imports, rule generation and output writes are excluded. Report median wall-clock seconds and additional peak sampled RSS above the loaded-input baseline (MiB). The 2 ms sampling interval may miss brief peaks and results depend on hardware, library versions and allocation behavior. The process RSS includes native allocations; this is not equivalent to Python-only `tracemalloc` memory. Confidence changes the number of rules, not the mining work, so mining runtime is benchmarked by support alone. All three miners are compared by exact itemset identities and counts, and rule identities and metrics, not only totals. The archived comparison at the baseline compares actual saved keys and metrics; the other 15 configurations compare archived totals. Randomized tests also compare the native algorithms to brute force.

## Git integration
The new files are `src/eclat_model.py`, `src/member4_native.py`, `src/benchmark_member4.py`, `src/visualize_member4.py`, `src/run_eclat.py`, `tests/test_member4.py`, `requirements-member4.txt`, `MEMBER4_README.md`, `reports/member4_paper_draft.md`, and `results/member4/`. Copy them onto the association-mining branch (preserve the paths), review with `git status`, commit, and push your own branch. Do not commit `.venv` or `__pycache__`. Do not overwrite or commit raw patient data unnecessarily.


## Final validated benchmark results

All 36 benchmark runs completed successfully. All 16 threshold configurations produced identical frequent itemsets and association rules across the three algorithms.

| Support | Apriori time (s) | FP-Growth time (s) | ECLAT time (s) | Apriori memory (MiB) | FP-Growth memory (MiB) | ECLAT memory (MiB) |
|---:|---:|---:|---:|---:|---:|---:|
| 10% | 0.224 | 2.837 | 0.080 | 4.555 | 639.492 | 11.012 |
| 5% | 0.212 | 9.504 | 0.093 | 5.562 | 627.934 | 12.543 |
| 2% | 0.486 | 59.263 | 0.164 | 6.867 | 634.824 | 14.336 |
| 1% | 1.018 | 241.659 | 0.242 | 9.051 | 629.465 | 14.613 |

ECLAT achieved the lowest median execution time across all
four minimum support thresholds, while Apriori consumed the
least additional sampled process memory.

At 1% minimum support, ECLAT achieved approximately 4.2 times
the speed of Apriori and 997 times the speed of FP-Growth.
The larger number of frequent itemsets at lower support
thresholds was associated with increased execution time.

FP-Growth exhibited substantially higher execution time and
memory consumption in the tested implementation. Diagnostic
profiling at 10% support recorded 2.560 seconds in total,
including 1.421 seconds for FP-tree setup and 1.113 seconds
for itemset generation. Pandas array conversions and sparse
array operations were also observed.

These findings indicate implementation-specific processing
overhead. They do not establish that FP-Growth is universally
less efficient than Apriori or ECLAT.

ECLAT's vertical transaction-ID representation improved
execution speed in this experiment, but required more
additional sampled memory than Apriori. This demonstrates a
trade-off between execution speed and memory efficiency.

The experiments were conducted on Windows using Python
3.10.10, mlxtend 0.23.4, pandas 2.3.3, NumPy 2.2.6
and psutil 7.2.2. Each configuration was executed three
times, with median values reported.
