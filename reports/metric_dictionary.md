# Measurement contracts

Each source row is one logged candidate-pool exposure. Use the source's calendar date. The earliest date present is April 9 despite the historical filename starting April 8. Independent sessions, platform-wide activity and signup dates are unavailable here.

| Metric | Numerator and denominator | Interpretation |
| --- | --- | --- |
| Meaningful views per observed user-day | Daily sum of qualifying views / distinct users with any logged exposure in that source | A qualifying play reaches the smaller of 18 seconds and the clip's length. Observed users remain in the denominator if all of their playback records are invalid. |
| Meaningful-view rate | Qualifying views / valid playback exposures | Measures yield at an exposure opportunity. |
| Mean watch seconds | Sum of play milliseconds / 1,000 / valid playback exposures | Includes zero plays and playback beyond one clip length. |
| Completion | Plays reaching the clip length / valid playback exposures | A replay counts once toward the binary outcome. |
| Quick-skip proxy | Plays below the smaller of 3 seconds and clip length / valid playback exposures | Zero-play impressions count. A fully watched two-second clip is a completion. A zero on a click-to-play surface may mean a thumbnail was passed. |
| Like, share, follow, negative feedback | Sum of the corresponding binary flag / all logged exposures | Forward is the share action. Hate is the logged negative feedback event. |
| Creator breadth | Average distinct known creators per observed user-day and source | Report creator coverage and exposure volume alongside this raw count. A higher count can follow from more exposures. |
| D1 / D7 observed return | Users with an exposure exactly one/seven days after first observed exposure / users in that first-observed cohort | Includes either source. Blank means the follow-up date falls outside the observation window. It is a candidate-pool revisit measure. |

Valid playback requires nonnegative play time and positive clip length. The data contain 65,794 invalid playback records and 4,628 differences between the recomputed meaningful flag and the provided long-view flag among valid records. This project consistently uses the documented threshold calculated from raw fields. Timestamp/user/video/tab keys also repeat. The release provides no unique impression ID, so the analysis preserves the published rows and reports key collisions by file. Feature-table joins preserve the exposure grain. [Audit results](tables/quality.csv)

A daily rate describes one day and source. Period rates sum event counts or weight daily rates by the correct denominator. The North Star uses observed user-days as its weekly denominator. A person seen on three days contributes three user-days. Candidate-pool coverage changes with the recommendation policy, so changes in the North Star can also reflect changes in observability.
