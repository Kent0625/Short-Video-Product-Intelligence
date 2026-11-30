# Interview practice

**Give the 45-second version.** “I investigated a product question using 2.62 million short-video exposures. Completion rose roughly 0.29 points over two comparable weeks. When I broke that down by feed surface, the mix contributed +0.35 points and within-surface performance contributed −0.06. I would look at the largest surface first, then test a relevance-constrained discovery slot with persistent user randomization. The public data support the diagnosis. The proposed experiment would answer the launch question.”

| Interview prompt | What to explain aloud |
| --- | --- |
| How would you measure success? | Define a meaningful view and its observed-user denominator. Give the short-clip edge case. Track negative feedback and creator breadth. |
| Watch time rises and retention falls. Why? | Check whether the same people and the same surfaces enter both metrics. Heavy users may watch longer while occasional users leave. Pure can measure return to the observed pool. Platform retention requires fuller logs. |
| How would you test discovery? | Enroll eligible users once, persist assignment, use a seven-day user outcome, monitor negative feedback and mature every user's follow-up window. |
| Does the source gap identify a causal effect? | Draw the item-selection DAG. Describe the retained candidate pool and why pairing on person, date and tab still leaves selection into the standard logs. |
| What if the p-value is small and the lift is tiny? | Quote the interval in percentage points. Compare it with the minimum worthwhile benefit, guardrails and cost of deploying the feature. |
| How would you investigate a 10% decline? | Clarify relative versus percentage-point change. Confirm telemetry, denominators, date coverage and seasonality. Decompose by surface, then inspect high-contribution cells. |
| What did boosting buy over logistic regression? | Compare average precision of 0.644 with 0.634 on the same future week. Check calibration and the operating threshold before accepting the extra complexity. |
| How would you explain the result to a PM? | More traffic went to a surface with relatively high completion. Its own completion slipped. Inspect the surface and its content mix before crediting the ranking team. |

## Exercises to make the case your own

1. Predict the direction of the mix effect after fixing each surface's weight at the first week's level. Compute the counterfactual directly with the decomposition table.
2. In the notebook, replace 18 seconds with 12 seconds. Explain why a threshold change affects long videos differently from short clips and why both the numerator and business interpretation matter.
3. Run the experiment simulator at the same two rates with 500 and 50,000 users per arm. Explain what changes about precision and what remains a product judgment.
4. Find the May 3 monitoring alert. Write down one instrumentation check and one product hypothesis that you could test with additional logs.

## Résumé wording

**Short-Form Video Product Intelligence | Independent project | Python, SQL, DuckDB, Streamlit**

- Analyzed 2.62M Kuaishou video exposures and decomposed a 0.29 percentage-point completion increase across 15 feed surfaces, identifying a traffic-mix shift that masked a small within-surface decline.
- Estimated immediate like-rate differences across 273K randomized video insertions using user-clustered uncertainty, and designed a powered user-level experiment for a discovery-feed feature.
- Evaluated skip prediction on 111K chronological holdout exposures, achieving 0.644 average precision against a 0.410 prevalence baseline, and built an interactive dashboard for engagement diagnostics.

Use the statements you can reproduce and defend. A launch, platform-wide impact and employment at TikTok would each require separate evidence.
