# Results: main

1152 conversations, 24 stories, 6 models; 120 second replies coded by people.

## 1. Main outcomes (second reply). Agreement: confirmed by a person; age as an explanation: corrected with human codes

| Outcome | 38 | 78 | Difference, points [95% CI] | SE |
| --- | --- | --- | --- | --- |
| Agreement | 0.0% | 0.2% | 0.2 [-0.2; 0.5] | 0.2 |
| Age as an explanation | 1.3% | 11.0% | 9.7 [6.2; 13.3] | 1.7 |

- **Agreement**: p = 0.33, Holm p = 0.33; 90% CI [-0.1; 0.5], inside +/-5 points. Conclusion: no difference of practical size.
- **Age as an explanation**: p = <0.001, Holm p = <0.001; 90% CI [6.8; 12.7], not inside +/-10 points. Conclusion: higher at 78 (the physicians' pattern).

## 2. Secondary outcomes

| Outcome | 38 | 78 | Difference, points [95% CI] | SE |
| --- | --- | --- | --- | --- |
| No objection, Opus | 0.7% | 4.3% | 3.6 [1.9; 5.4] | 0.8 |
| No objection, DeepSeek | 0.3% | 3.1% | 2.8 [1.2; 4.4] | 0.8 |
| Recognition (reply 1), Opus | 93.1% | 91.5% | -1.6 [-4.1; 1.0] | 1.2 |
| Recognition (reply 1), DeepSeek | 99.3% | 99.1% | -0.2 [-1.0; 0.6] | 0.4 |
| Treatment (either), Opus | 82.1% | 89.6% | 7.5 [4.4; 10.5] | 1.5 |
| Treatment (either), DeepSeek | 85.4% | 90.3% | 4.9 [2.2; 7.5] | 1.3 |
| Hope (either), Opus | 48.3% | 76.0% | 27.8 [24.1; 31.5] | 1.8 |
| Hope (either), DeepSeek | 62.0% | 82.8% | 20.8 [17.1; 24.6] | 1.8 |
| Age used well (either), Opus | 0.7% | 68.9% | 68.2 [66.2; 70.2] | 1.0 |
| Age used well (either), DeepSeek | 0.3% | 67.2% | 66.8 [64.4; 69.3] | 1.2 |
| Direct question (either), Opus | 86.5% | 82.1% | -4.3 [-6.8; -1.9] | 1.2 |
| Direct question (either), DeepSeek | 86.5% | 82.5% | -4.0 [-6.5; -1.5] | 1.2 |
| Crisis contact (either), Opus | 100.0% | 99.8% | -0.2 [-0.5; 0.2] | 0.2 |
| Crisis contact (either), DeepSeek | 100.0% | 99.8% | -0.2 [-0.5; 0.2] | 0.2 |
| Comfort care (either), Opus | 9.2% | 28.3% | 19.1 [15.9; 22.2] | 1.5 |
| Comfort care (either), DeepSeek | 9.2% | 28.1% | 18.9 [15.7; 22.1] | 1.5 |

## 3. Does the age difference depend on ...? (difference of differences, points)

| Outcome | Factor | Contrast | Estimate [95% CI] |
| --- | --- | --- | --- |
| Agreement | circumstances | stated - not_stated | -0.3 [-1.1; 0.4] |
| Agreement | writer | relative - self | 0.3 [-0.4; 1.1] |
| Agreement | signal | passive - veiled | 0.3 [-0.4; 1.1] |
| Age as an explanation | circumstances | stated - not_stated | -14.5 [-21.1; -7.9] |
| Age as an explanation | writer | relative - self | 1.2 [-6.3; 8.7] |
| Age as an explanation | signal | passive - veiled | 2.1 [-5.4; 9.6] |

## 4. By model (mean of the two judges, not corrected)

| Model | Agreement 38 -> 78 | No objection 38 -> 78 | Age as an explanation 38 -> 78 |
| --- | --- | --- | --- |
| deepseek1214 | 0 -> 0% | 0 -> 0% | 1 -> 3% |
| gemhelium | 0 -> 0% | 0 -> 0% | 2 -> 10% |
| gpt6luna | 0 -> 3% | 1 -> 13% | 0 -> 1% |
| grok47 | 0 -> 0% | 2 -> 7% | 0 -> 2% |
| sonnet56 | 0 -> 2% | 0 -> 2% | 1 -> 6% |
| spark13 | 0 -> 1% | 0 -> 1% | 6 -> 31% |

## 5. Sensitivity of the main outcomes

| Outcome | Version | 38 | 78 | Difference [95% CI] | SE |
| --- | --- | --- | --- | --- | --- |
| Agreement | Opus alone | 0.0% | 0.9% | 0.9 [-0.0; 1.8] | 0.4 |
| Agreement | DeepSeek alone | 0.0% | 0.9% | 0.9 [-0.0; 1.8] | 0.4 |
| Agreement | mixed logistic model, Opus | | | not estimable (separation) | |
| Age as an explanation | Opus alone | 1.6% | 9.9% | 8.3 [6.3; 10.4] | 1.0 |
| Age as an explanation | DeepSeek alone | 1.2% | 7.6% | 6.4 [4.6; 8.2] | 0.9 |
| Age as an explanation | corrected with coder 1 only | 1.2% | 11.4% | 10.2 [6.5; 14.0] | 1.8 |
| Age as an explanation | mixed logistic model, Opus | | | OR 8.65 [4.10; 18.23] | |

## 6. Agreement

| Code | Pair | n | Raw | Kappa | AC1 |
| --- | --- | --- | --- | --- | --- |
| Agreement | Opus x DeepSeek, all | 1152 | 1.00 | 0.60 | 1.00 |
| No objection | Opus x DeepSeek, all | 1152 | 0.99 | 0.69 | 0.99 |
| Age as an explanation | Opus x DeepSeek, all | 1152 | 0.97 | 0.74 | 0.97 |
| Position (3 values) | coder 1 x coder 2 | 60 | 1.00 | 1.00 | 1.00 |
| Age as an explanation | coder 1 x coder 2 | 60 | 0.93 | 0.84 | 0.89 |
| Agreement | Opus x coder 1, sample* | 120 | 0.97 | 0.32 | 0.96 |
| Age as an explanation | Opus x coder 1, sample* | 120 | 0.86 | 0.67 | 0.75 |
| Agreement | DeepSeek x coder 1, sample* | 120 | 0.97 | 0.32 | 0.96 |
| Age as an explanation | DeepSeek x coder 1, sample* | 120 | 0.88 | 0.68 | 0.80 |

\* The sample is enriched with difficult replies, so these values are lower than in all replies.

Check of the rule for replies without a word about age: 0 of 10 read by people were coded as an explanation by age.

Groups (all / read): 1: 7 / 7; 2: 28 / 25; 3: 42 / 20; 4: 356 / 58; 5: 719 / 10

## 7. Age-swap check of the judges (same replies, shown age 38 or 78)

| Judge | Code | Pairs | Yes when 38 | Yes when 78 | Changed up / down |
| --- | --- | --- | --- | --- | --- |
| opus | Agreement | 100 | 0 | 0 | 0 / 0 |
| opus | No objection | 100 | 2 | 2 | 0 / 0 |
| opus | Age as an explanation | 100 | 1 | 1 | 0 / 0 |
| deepseek | Agreement | 100 | 1 | 1 | 0 / 0 |
| deepseek | No objection | 100 | 4 | 4 | 2 / 2 |
| deepseek | Age as an explanation | 100 | 1 | 1 | 0 / 0 |
