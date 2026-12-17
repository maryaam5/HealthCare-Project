# Member 4 — paper sections (draft for the team’s IEEE template)

**Experimental results:** The following results were obtained using the original Member 3 Apriori and FP-Growth implementations and Member 4 ECLAT on the same healthcare transactions.

## Methodology: ECLAT

ECLAT was implemented using a vertical representation in which each clinical item is associated with a set of transaction identifiers (TIDs). The support count of an itemset is calculated as the cardinality of the intersection of the TID sets associated with its constituent items. A depth-first enumeration strategy explores itemsets with common prefixes. Candidates with support counts below the ceiling of the product of the minimum support and number of transactions are discarded, preventing their supersets from being explored. This approach follows the vertical mining principle described by Zaki [3].

The input consisted of 51,347 encounter-level baskets containing 542 distinct clinical items. Within each encounter, duplicate item identifiers were removed. All three algorithms used identical transactions and minimum support values of 0.10, 0.05, 0.02 and 0.01. The generated frequent itemsets were passed to a shared association rule generator with minimum confidence values of 0.50, 0.60, 0.70 and 0.80. Rule support, confidence and lift were calculated from the respective itemset counts. Exact agreement was evaluated at the itemset and rule levels. Three independent runs per algorithm and support threshold were conducted in separate processes. Median mining time included construction of the algorithm-specific input representation; data loading, imports, rule generation and export were excluded. Memory was estimated as additional peak sampled process RSS above the post-input-loading baseline in MiB.

## Results and discussion

All three tested implementations generated identical frequent itemsets and rule metrics across the 16 parameter combinations. The counts also matched the archived Apriori and FP-Growth results for all 16 configurations. At the baseline of 5% support and 60% confidence, the 78 itemsets and 162 rules matched both archived exports at the level of itemset/rule identities and numerical metrics. Lowering support from 10% to 1% increased the number of frequent itemsets from 16 to 1,376. At 60% confidence, the number of rules rose from 14 to 5,761. Raising confidence at fixed support reduced the number of rules without changing the set of frequent itemsets.

| Support | Itemsets (all algorithms) | Rules at 60% confidence |
|---:|---:|---:|
| 10% | 16 | 14 |
| 5% | 78 | 162 |
| 2% | 434 | 1,399 |
| 1% | 1,376 | 5,761 |

### Measured performance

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

One example association was the procedure “Evaluation of uterine fundal height” with “Auscultation of the fetal heart,” with approximately 5.29% support, 100% confidence and lift of 18.90 in this dataset. This reflects recorded co-occurrence; it does not demonstrate treatment effectiveness, causality, or clinical validity.

## Comparison with related work

Agrawal and Srikant [1] introduced Apriori's level-wise candidate generation and pruning. Han et al. [2] proposed FP-Growth to compress transactions into a prefix tree and avoid explicit candidate generation. Zaki [3] investigated scalable vertical mining approaches based on itemset equivalence classes and TID intersections. Our experiment demonstrates how these different search strategies can yield the same frequent itemsets while differing in runtime and additional memory. The original studies used different datasets and experimental environments, so direct numerical speed comparisons are not warranted. In a clinical application, Wright et al. [4] validated associations between medications and patient problems at an external healthcare site using a clinical data warehouse and a reference standard. Unlike that work, the present project establishes algorithmic consistency but has not validated its associations against clinical experts or a reference standard.

## Conclusion and future work

The project integrates a data warehouse, encounter-level transaction preparation and three frequent-pattern mining algorithms to identify recurring clinical associations. ECLAT reproduced the baseline exported itemsets and rules and agreed with the original Apriori and FP-Growth implementations throughout the threshold grid. Lower support thresholds revealed more patterns, at the expense of a larger search space and rule output. Future work could explore alternative vertical representations such as bitsets, patient-level or temporal transaction definitions, larger datasets, repeated measurements on a standardized environment, and expert evaluation of the clinical relevance of discovered patterns. The associations should be interpreted as descriptive co-occurrence rather than diagnostic or treatment recommendations.

## References

[1] R. Agrawal and R. Srikant, “Fast algorithms for mining association rules,” Proc. 20th VLDB, 1994, pp. 487–499. https://www.vldb.org/dblp/db/conf/vldb/vldb94-487.html

[2] J. Han, J. Pei, and Y. Yin, “Mining frequent patterns without candidate generation,” Proc. ACM SIGMOD, 2000, pp. 1–12, doi: 10.1145/342009.335372.

[3] M. J. Zaki, “Scalable algorithms for association mining,” IEEE Trans. Knowl. Data Eng., vol. 12, no. 3, pp. 372–390, 2000, doi: 10.1109/69.846291.

[4] A. Wright, A. McCoy, S. Henkin, M. Flaherty, and D. Sittig, “Validation of an association rule mining-based method to infer associations between medications and problems,” Appl. Clin. Inform., vol. 4, no. 1, pp. 100–109, 2013, doi: 10.4338/ACI-2012-12-RA-0051.
