# A feed can improve its headline completion rate while its largest surface slips

**Decision memo · Short-form video product intelligence**

A product manager sees longer watches and wants to expand discovery. First, check whether people are finding more videos worth watching, and whether the mix of places where recommendations appear has changed. This case uses real Kuaishou logs and a hypothetical product decision.

## What changed

The two complete Monday–Sunday weeks inside the intervention window make a useful comparison. Standard candidate-pool recommendations recorded the following outcomes.

| Metric | April 25–May 1 | May 2–8 |
| --- | ---: | ---: |
| Logged exposures | 115,574 | 112,755 |
| Mean watch time per valid exposure | 21.71 s | 21.79 s |
| Meaningful views per observed user-day | 0.579 | 0.585 |
| Completion per valid exposure | 13.79% | 14.07% |
| Negative feedback per exposure | 0.068% | 0.098% |
| Distinct observed creators per user-day | 1.83 | 1.85 |

Watch time and meaningful views both edged up. Recorded negative feedback also increased from a small base. The movements describe these two weeks. A single before-and-after comparison cannot attribute them to a product release. [Weekly results](tables/weekly.csv)

## What the average hides

Completion rose **0.288 percentage points**. An exact two-period decomposition attributes **+0.353 pp** to shifts in the share of exposures across the 15 feed surfaces and **−0.065 pp** to completion changes within surfaces. The largest surface, tab 1, grew from 74.36% to 77.24% of valid exposures. Its own completion rate fell from 15.53% to 15.37%. This surface alone contributed +0.446 pp through mix and −0.123 pp through its rate change.

For each surface, multiply the change in exposure share by its average rate to get its mix contribution. Multiply the change in rate by its average share to get its within-surface contribution. Summing both terms across surfaces exactly reconstructs the observed change. The attribution is accounting. Ranking changes, item length, instrumentation and shifts in user intent remain possible explanations for the within-surface component. [Decomposition by surface](tables/decomposition.csv) · [SQL](../sql/root_cause.sql)

## What random exposure tells us

Across April 22–May 8, 31.48% of valid standard exposures and 8.60% of valid random insertions reached the meaningful-view threshold. Restricting to the same person, day and surface, then averaging each person's paired comparisons equally, yielded 36.79% and 8.09% across **22,725 paired users**. The paired difference was **−28.71 pp**, with an approximate user-level 95% interval of −29.14 to −28.28 pp. Pairing changes the population and weighting. Candidate-pool filtering, slot context and the choice of item still matter. This gap cannot predict the effect of launching a discovery feed. [Shared-window results](tables/same_window.csv) · [Matched results](tables/matched.csv)

The random insertions support a narrower question. For a random slot, what immediate response would we expect if the video were drawn uniformly from clips up to 15 seconds, compared with clips over 15 and up to 30 seconds? Like rates were **0.691%** and **0.545%** across 273,072 eligible insertions. The difference was **+0.147 pp** (user-clustered 95% interval +0.085 to +0.208 pp). This compares two collections of videos. Creators and content also vary between them. The result motivates a discovery candidate test. It gives no estimate of what editing an individual video would accomplish. [Randomized pool analysis](tables/random_pool.csv) · [Identification assumptions](causal_design.md)

## What the product team should do

1. **Review tab 1 first.** Inspect its duration and user-activity mix, compare positive-play versus zero-play events and audit repeated event keys. Ask the surface owner whether ranking or logging changed. Maintain a fixed-surface-mix view alongside the headline KPI.
2. **Test a constrained discovery slot.** Select an unseen creator within an existing relevance floor. Randomize persistently by user. Measure seven-day discovery success and require acceptable bounds on negative feedback and return. The logged random insertions provide evidence for the design. A user-level experiment provides evidence for a launch. [Experiment brief](experiment_design.md)
3. **Use skip prediction for diagnosis.** Gradient boosting achieved average precision of **0.644**, compared with **0.410** for the prevalence baseline on 111,208 future standard-feed exposures. The model's strongest permutation signal was the feed surface. Before using the score to rank content, inspect calibration and utility within each interface. [Model scores](tables/models.csv) · [Feature importance](tables/importance.csv)
4. **Investigate alerts before taking action.** The seven-day rolling monitor flagged random-insertion completion on May 3 above its upper band. Check exposure volume and surface mix for that source. One month of filtered data supports short-horizon monitoring. It provides limited evidence about growth or seasonality. [Monitoring output](tables/monitor.csv)
