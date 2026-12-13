# UniBee · ITM School of FutureTech

## Live ITM prompt comparison

On 14 December 2026 (India time), the evaluator ran Gemini 3.1 Flash-Lite with the same 14 public ITM summaries, 15 answerable questions and 11 additional checks per version. It rotated prompt order by question. The 45 live trials used the real provider. A separate timeout test used a simulated error. No volunteers took part.

| Prompt | Verified Gemini answers | Invalid outputs | Median provider time | Mean including retries | Reported tokens | Application checks |
|---|---:|---:|---:|---:|---:|---:|
| V1 · Instructions and JSON format | 13/15 (86.7%) | 2 | 918.43 ms | 5.45 s | 5,306 | 26/26 |
| V2 · Adds two examples | 12/15 (80.0%) | 3 | 873.50 ms | 7.58 s | 6,013 | 26/26 |
| V3 · Adds history and specific evidence rules | 15/15 (100%) | 0 | 921.93 ms | 1.56 s | 6,379 | 26/26 |

**Why V3 remains the default.** V3 returned a valid quotation with the expected fact on every answerable case. V1 and V2 both needed local excerpts for the AC hostel room and placement support. V2 also needed one for eligibility. V3 used 1,073 more tokens than V1. V2 had the shortest median time. One run cannot establish a general advantage or isolate the effect of history from the wording change.

**What the checks measure.** Each accepted answer needed the expected text fragment, a valid citation number and an exact match to the cited passage. All 40 accepted Gemini answers passed these checks. No unsupported quotation was detected among those 40. The five rejected outputs received no Gemini credit. Their local excerpts contained the expected facts, so all 78 application checks passed. The 11 additional cases per version covered ambiguity, unrelated input, low confidence, instruction override, privacy, invalid upload, timeout, deadline, exam timetable, directory and attendance policy.

**Search quality.** Retrieval found a passage with the target category and reference fragment in the top three for 15/15 questions. The first passage qualified for 13/15. Averaging the fraction of relevant passages per question gave 78.89%. For example, the university question ranked the campus address first. V3 correctly cited the second passage. These checks measure agreement with the project’s summaries. They cannot establish completeness or independent factual accuracy.

**Reliability.** The provider returned two HTTP 429 rate limits and one HTTP 503 temporary failure. All recovered on retry, with 45 completed trials in 48 HTTP attempts and zero terminal API failures. Backoff raised mean times. Token totals count usage reported on completed calls. Latency excludes browser rendering. The extra injected timeout is excluded from provider figures.

[Summary CSV](comparison.csv) · [V1](prompt1.json) · [V2](prompt2.json) · [V3](prompt3.json) · [Retry log](provider.log)
