# Which effect can these logs identify?

The publisher sampled a finite pool of videos. On selected requests it replaced a random slot with a uniformly drawn pool item. The release retained users with at least ten random exposures. Pure also keeps only candidate-pool videos in the standard logs. The observation unit is an exposure. A full-feed strategy assigned persistently to users would be a different intervention. [Authors' paper, section 3](https://jiawei-chen.github.io/paper/kuairand.pdf)

```mermaid
flowchart LR
    U[User interests and surface] --> S[Standard item selection]
    U --> Y[Immediate response]
    R[Random pool draw] --> I[Displayed item]
    S --> I
    I --> Y
    I --> K[Item belongs to retained pool]
```

**Descriptive comparison.** The matched SQL requires valid playback in both sources for a person, date and surface. Each qualifying cell has equal weight within its user, and each paired user has equal weight in the final mean. The interval uses the variation in the user-level paired differences. It conditions on the observed calendar dates, treats users as independent clusters and measures sampling uncertainty. It does not account for selection bias or common shocks across days.

**Randomized item-pool question.** Restrict to random insertions and define treatment using basic video metadata, before looking at engagement. The short pool contains 780 items with known duration up to 15 seconds. The medium pool contains 963 over 15 through 30 seconds. Uniform item assignment induces arm probabilities proportional to those pool sizes, so a 50/50 sample ratio check would be inappropriate. Estimate an exposure-weighted difference in mean likes. Use a difference of ratio means with a user-clustered sandwich standard error to allow dependence across exposures from the same person. The comparison concerns the fixed catalogue observed here. [SQL estimator](../sql/random_pool.sql)

**Assumptions for a causal reading.** The recorded random items must follow the documented uniform mechanism. The two pools' durations must be correctly recorded and stable. Logging, impression visibility and inclusion in the released user sample must preserve comparability of the two draws. Earlier exposures must not change the immediate assignment mechanism for later slots. The contrast includes every difference between the two pools. Generalizing to another catalogue, to persistent feed changes, or to platform retention needs additional evidence.

**Why pairing and randomization give different answers.** Matching balances the person, day and tab for a source comparison. Random pool assignment answers a question about which items appear *within* inserted slots. Neither workflow recovers unlogged standard-feed slots. The paper does not supply all production propensities needed for a general off-policy evaluation. Reweighting the filtered rows by their observed source frequency would treat a release artifact as an assignment probability.
