# UniBee | AI-powered college information chatbot

## Abstract
UniBee helps applicants, parents, students and staff locate public campus information. A neural network estimates the topic, a vector index locates source passages and an optional language model selects sentences for citation. In a controlled experiment, the selected classifier correctly labelled 159 of 180 synthetic test questions. Retrieval found the expected evidence for 15 of 15 answerable benchmark cases. These small, constructed tests establish feasibility. See the live comparison below for provider results. V3 verified 15 of 15 ITM answers in one live run. Performance with students remains unmeasured.

## Introduction and problem definition
A student seeking an admission deadline may encounter a brochure, a calendar and a notice with different dates. A keyword match on “admission” can find the form while missing the requested date. An answer that gives the semester start date may look convincing and still be wrong. UniBee makes the evidence visible and gives administrators a way to revise it.

The existing workflow considered here is manual browsing of notices, search and office enquiries. This is a design scenario, with no claim of measured response times or adoption at a particular college. A fixed FAQ tree requires users to know its labels. Free-text retrieval makes a different trade-off by admitting ambiguous questions and imperfect matches.

## Objectives and proposed system
1. Compare three neural architectures under one family-disjoint split.
2. Keep facts in editable sources so a fee change needs no classifier retraining.
3. Demonstrate grounded responses, explicit uncertainty, feedback and removal of guest history.
4. Make model errors, query latency and retrieval evidence inspectable independently.

The React client offers guest chat and direct browsing. FastAPI validates requests, checks ownership, runs inference and records interactions. SQLite maintains relational state. Chroma holds derived vectors and passage metadata. Administrators manage public text and view aggregate activity. See the [architecture diagrams](Diagrams.md).

## Literature and technology
Lewis et al. combined parametric generation with retrieval from external memory in [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). UniBee uses a modular inference-time variant. The retriever and generator are not jointly trained. Reimers and Gurevych described efficient semantic comparison using sentence embeddings in [Sentence-BERT](https://arxiv.org/abs/1908.10084). UniBee uses a pretrained MiniLM encoder for passage similarity and independently learns a smaller task-specific embedding for intent prediction.

## Dataset and preprocessing
The generator defines 20 topics for each of 12 intents. Five question styles per topic give 1,200 synthetic rows. Each row contains a stable ID, text, target, split and synthetic provenance. One variant drops a character from the first word. Some short prompts are intentionally terse. Five variants stay together. Per class, 14 topic groups train, three validate and three test. This yields 840, 180 and 180 rows. The order is fixed, with seed 42 controlling phrase choices and training. A character 3–5 gram TF-IDF audit found no train/test pair above 0.85 cosine similarity. Related vocabulary and shared style templates still make this easier than real student traffic.

The labels cover admission, courses, fees, scholarship, examination, placement, campus facilities, faculty, events, college policies, contact information and general campus queries. The academic calendar maps to the final category. Out-of-domain cases remain separate from the 12-class softmax. English-only synthetic labels assume a single primary intent. A multi-topic request may need a follow-up.

## Neural network implementation
TextVectorization learns a training-only vocabulary capped at 5,000 tokens. It lowercases, strips punctuation and produces 40 integer positions. Masking excludes padding. The embedding table turns token indices into trainable vectors. The baseline averages them. The LSTM learns ordered state, and the bidirectional model concatenates forward and backward representations. Each branch applies dropout, a 64-unit ReLU layer and 12 softmax outputs. Adam minimizes sparse categorical cross-entropy. The selected pooling network has 28,172 trainable parameters.

### Training, tuning and model selection
Each epoch ends with validation inference. A callback computes macro F1 before checkpointing. ReduceLROnPlateau responds to validation loss after three stagnant epochs. Early stopping monitors macro F1 with patience seven. Only the winning checkpoint sees the test split.

| Encoder | Embedding | Units | Dropout | Learning rate | Batch | Epochs run / cap | Best epoch | Validation macro F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Average pooling | 64 | — | .20 | .005 | 16 | 17 / 25 | 10 | .8271 |
| LSTM | 96 | 48 | .35 | .003 | 32 | 14 / 35 | 7 | .8211 |
| BiLSTM | 128 | 64 per direction | .30 | .001 | 32 | 15 / 50 | 8 | .8062 |

Pooling won by 0.0060 over LSTM. Short topic words may carry most of the signal. Several hyperparameters changed together, so this comparison cannot identify a causal advantage of pooling. The best checkpoint reached 100% training accuracy and 82.78% validation accuracy, with losses 0.0046 and 0.7026. This gap is a warning about overfitting. The test set yielded 88.33% accuracy, 89.23% macro precision, 88.33% macro recall and 88.22% macro F1. Five placement questions went to contact information and four contact questions went to faculty. The next data collection should focus on these boundaries.

![Training and validation accuracy](../artifacts/graphs/accuracy.png)
![Training and validation loss](../artifacts/graphs/loss.png)
![Confusion matrix](../artifacts/graphs/confusion.png)

## RAG and document processing
PDF extraction retains physical page numbers. UTF-8 TXT and CSV use page 1. After whitespace cleanup, 700-character windows overlap by 100 characters. The document title and passage produce a normalized 384-dimensional embedding. Chroma stores cosine-search vectors and the title, document ID, page, category, update time and sample flag.

For confidence at least 0.65, category search adds candidates and a 0.045 ranking bonus. Global search also runs to recover from mistakes. Below threshold only global search runs. The default floor is 0.41. Candidates more than 0.12 below the leading similarity are removed and up to three survive. Selected sensitive attributes such as deadlines require explicit matching language. These thresholds are heuristic. A source can be topically similar without answering the question. In offline mode the first passage is labelled as a closest excerpt. Users can inspect the other candidates.

## LLM selection and prompt engineering
Gemini was specified for the project. Its [structured output interface](https://ai.google.dev/gemini-api/docs/structured-output) supports a compact response contract. The provider protocol isolates HTTP transport from retrieval. The request uses an environment-selected model, server-side header, temperature 0.1, 2,048 output token limit and an 18-second HTTP timeout. Usage metadata is stored when supplied. A timeout, rate limit or malformed answer falls back to an explicitly labelled local excerpt. Missing evidence bypasses generation.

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

[Results and retries](../artifacts/evaluation_results/live/20261213T190731Z-itm/Comparison.md) · [All three prompts](../artifacts/evaluation_results/live/20261213T190731Z-itm/comparison.csv) · [ITM evaluation cases](../ai/datasets/itm_cases.csv) · [V3 evidence and predictions](../artifacts/evaluation_results/live/20261213T190731Z-itm/prompt3.json)

### ITM sources and observed behaviour

The [14 project summaries](../knowledge_base/itm/futuretech.csv) use the [school page](https://www.itm.edu/school-of-futuretech/) and [admissions instructions](https://www.itm.edu/school-of-futuretech/admission/) reviewed on 14 December 2026. UniBee quotes these local summaries. It does not fetch a fresh webpage per question. Confirm fees and dates with admissions.

![Live response showing Gemini and the expanded admissions source](presentation/itm-live-expanded.png)

A separate browser request during a rate limit produced the labelled excerpt below. It is outside the benchmark.

![Retrieval fallback during an actual rate limit](presentation/itm-answer.png)

![Campus Explorer shows the source and review date](presentation/itm-tuition.png)

The validator accepts complete sentences copied from the identified passage. It checks one-based source range and sentence membership before rendering the citation. This intentionally limits paraphrasing. Exact quotation cannot establish truth, currency, completeness or relevance. For example, a true date from the wrong notice still misleads. Stale documents and omissions can cause errors even when every quote matches.

## Database design
Users are pseudonymous browser tokens. A conversation owns question/answer pairs. Each pair links to a prediction, saved flag and optional vote. Foreign-key cascades remove dependent records on deletion. Documents link to metadata and optional FAQ rows. Training runs link to evaluation snapshots by version. Admin authentication uses salted scrypt and expiring hashed bearer tokens. The service reads its single configured admin identity from the environment at startup.

## Earlier offline regression results on fictional data
The [case file](../ai/datasets/cases.csv) was authored against the [fictional source rows](../knowledge_base/sample_data/campus.csv) with explicit expected text fragments or response statuses. These references are project-authored and have no independent college sign-off. The 26 cases include one simulated outage, an upload rejection, one contextual follow-up, uncertain input and abuse attempts. Tests run with a separate temporary database. Predicted intent is recorded separately from response correctness. Blocked requests skip inference.

- All 26 behavior checks passed after a regression fix. Initially the deadline case retrieved a semester start. The new attribute check requires deadline evidence. Reusing this case for a fix makes this a regression suite.
- On 15 answerable cases, recall@3 was 100%. A hit requires the expected category and answer fragment. Mean fraction of returned passages satisfying both was 96.67%. First-source relevance was 100%.
- All returned excerpts had valid reference indices and matched source text. These are mechanical citation and quote checks. The offline baseline excludes provider statistics. See the separate live comparison. The simulated timeout is excluded from live statistics.
- Mean elapsed service time in the final baseline run was 8.58 ms, including the upload check. This excludes startup, browser, HTTP and production contention. The 35 pytest cases also exercise ownership, ingestion, provider failures and deletion. Browser smoke testing covers real API requests through the Vite proxy.
- Dashboard satisfaction equals positive votes divided by votes cast. No votes yields an empty value. No survey results or production feedback were supplied. The assisted tests cannot estimate student satisfaction.

## Separate synthetic demonstration and student pilot

The Sample campus option in [UniBee](http://localhost:5181/#chat) searches 46 fictional entries for 2026–27 and the 2027–28 admission cycle. It uses an isolated search collection and the same Gemini provider as the ITM source. It covers five daily class schedules, four admission and fee entries, 15 fictional staff profiles, two attendance policy entries and 20 notices. The practical date and exam start notice do not constitute a full examination timetable. The public ITM app continues to withhold unsupported dates, directories and policy details.

[Five local checks](../artifacts/evaluation_results/synthetic-demo.json) found the intended excerpt and sample label for the final deadline, Monday schedule, Deep Learning instructor, attendance minimum and exam start. They are separate from Gemini scores.

![Synthetic Explorer showing the sample label on a fictional profile](presentation/fictional-faculty.png)

The [30 synthetic campus comments](../knowledge_base/synthetic/feedback.csv) sum to 105 rating points. Recounting the individual rows gives 16 positive (53.3%), 6 neutral (20.0%) and 8 negative (26.7%), averaging 3.50/5. These replace the inconsistent supplied totals. Scattered announcements and schedule changes motivate searchable notices. No student participated. These examples cannot measure chatbot satisfaction. The [pilot protocol](Student-pilot.md) covers consent, five tasks and outcome recording.

## Responsible AI, limitations and future work
Guest questions are retained and visible to administrators. A pattern filter masks detected private requests before persistence. It can miss identifiers and can reject legitimate content. Administrators must review text before upload. Extension, signature, active-content, size and page checks reduce risk. They cannot guarantee safe parsing of adversarial PDFs. Before public deployment add isolated extraction, malware scanning, audited access, retention limits, stronger identity management, request quotas, transport security, backup recovery and a campus privacy review. The embedded index and SQLite suit one local server. Scanned images need OCR. Character windows can split sentences. Better source versioning, multilingual validation, calibrated confidence, independent review and repeated-seed comparisons are priorities.

## Conclusion
The experiment shows that a small pooling model can route short synthetic questions effectively. Keeping global retrieval and visible sources makes classification mistakes easier to recover from. The next milestone is a blinded evaluation on consented real enquiries, with live model outputs judged against current official documents.

## Additional technical references
- [Keras bidirectional wrapper](https://keras.io/api/layers/recurrent_layers/bidirectional/) for the recurrent experiment.
- [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) for embedding provenance.
- [Gemini model catalog](https://ai.google.dev/gemini-api/docs/models) for deployment configuration.
