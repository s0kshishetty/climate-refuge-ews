# Calibration by risk band

Compare mean_predicted with share_recorded. Bands were fixed before this check. Overlapping monthly windows mean rows are not independent.

| period | band | rows | mean_predicted | share_recorded |
|---|---|---|---|---|
| validation | Low | 812 | 0.092 | 0.164 |
| validation | Moderate | 307 | 0.361 | 0.397 |
| validation | High | 245 | 0.63 | 0.567 |
| validation | Critical | 232 | 0.847 | 0.845 |
| historical_test | Low | 447 | 0.091 | 0.313 |
| historical_test | Moderate | 196 | 0.358 | 0.444 |
| historical_test | High | 141 | 0.635 | 0.596 |
| historical_test | Critical | 140 | 0.843 | 0.764 |
| historical_separate | Low | 417 | 0.091 | 0.228 |
| historical_separate | Moderate | 166 | 0.361 | 0.458 |
| historical_separate | High | 116 | 0.63 | 0.733 |
| historical_separate | Critical | 113 | 0.844 | 0.876 |
