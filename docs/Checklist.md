# Project 2 · Case Study 01 · College Information Chatbot

**Deep Learning and Neural Networks & AI Engineering, LLM and Prompt Engineering**

The 40-mark rubric covers eight areas. Use this map with the 15-slide UniBee presentation. The presentation is a separate deliverable.


Each row is worth five marks under the supplied rubric. The examiner assigns the score. Paths are relative to the repository root.

| Area | Slides | Implementation | Demonstration | Inspectable evidence |
|---|---|---|---|---|
| 1. Problem Definition and Understanding | 2–3 | docs/Report.md, knowledge_base/itm/futuretech.csv, frontend/src/main.tsx | Home and Explorer. Compare finding an application form with finding a missing deadline. | Fourteen public ITM summaries and problem statement |
| 2. Neural Network Architecture and Design | 4, 6 | ai/training/train.py, frontend/src/pages/Lab.tsx | AI Lab. Explain masking, pooling, recurrent branches, dropout and 12 outputs. | docs/Diagrams.md §2, artifacts/metrics/model.json, Keras summary |
| 3. Deep Learning Model Development and Implementation | 5–7, 9 | ai/preprocessing/generate.py, ai/datasets/intents.csv, ai/models/labels.json, backend/app/services/assistant.py | AI Lab playground. Try a familiar and an unfamiliar query. | ai/notebooks/UniBee.ipynb, ai/models/*.keras, split checks in tests/test_system.py |
| 4. Model Training, Tuning and Optimization | 7–9 | ai/training/train.py | AI Lab. Compare dimensions, batch sizes, learning rates, epochs and validation F1. | artifacts/metrics/comparison.csv, per-model JSON, predictions.csv, artifacts/graphs |
| 5. LLM Selection and Integration | 10–12 | backend/app/services/assistant.py, .env.example | Chat answer details and /api/health. Demonstrate retrieval mode and timeout recovery. | Provider contract tests, model configuration, token metadata. Live Gemini requires a key. |
| 6. Prompt Engineering and Workflow Design | 10–12 | backend/app/prompts/__init__.py, backend/app/services/search.py, backend/app/routes/documents.py | Admin upload, Explorer, Chat follow-up and source details | docs/Diagrams.md §§3–5, artifacts/evaluation_results/prompt1–3 JSON. Live results in artifacts/evaluation_results/live/20261213T190731Z-itm. |
| 7. Output Validation, Testing and Performance Evaluation | 9, 12–14 | backend/app/security/guards.py, backend/app/schemas, tests/test_system.py, ai/evaluation/run.py, frontend/smoke.mjs | Admin analytics and evaluation, Chat feedback and deletion, Swagger | ai/datasets/itm_cases.csv and live/20261213T190731Z-itm/comparison.csv, prompt1–3.json, provider.log |
| 8. Documentation, Demonstration and Viva | 1–15, especially 13–15 | README.md, docs/Report.md, docs/Diagrams.md, docs/Viva.md | Run the walkthrough below and explain the limitations | Executed notebook, diagrams, 15 slides with speaker notes, docs/UniBee-Speaking-Guide.md and 40 viva questions |

## Required demonstration evidence

| College requirement | Evidence |
|---|---|
| Working prototype | Run the two servers using README.md and open Chat, Explorer and AI Lab. |
| Python and Jupyter implementation | ai/notebooks/UniBee.ipynb contains executed training cells. The backend and frontend include dependency files. |
| Data collection and preprocessing | Synthetic questions, topic-family split and text vectorization on slides 5–7. ITM sources and synthetic records use separate indexes. |
| Five test cases | Slide 13 and live prompt3.json cases 03, 06, 08, 23 and 20. |
| Architecture | Slides 4, 6 and 10, plus seven Mermaid diagrams in docs/Diagrams.md. |
| Performance | Slides 8, 9 and 12. The classifier correctly labelled 159 of 180 synthetic questions. V3 answered 15 of 15 eligible ITM questions. |
| Responsible AI | Slide 14 covers privacy and evidence checks. Slides 11–12 explain fallbacks. |
| Limitations and future scope | Slide 15 and the closing sections of docs/Report.md. |
| Report and presentation | docs/Report.md and the separate UniBee presentation. Use docs/UniBee-Speaking-Guide.md and docs/Viva.md for rehearsal. |

## Five-minute walkthrough

1. **0:00–0:40** Open Home, switch theme, search “tuition” in Explorer and point out the ITM review date.
2. **0:40–1:35** Ask “How can I apply for admission?” Expand the cited passage and prediction details. Save the response and vote. Ask “What is the admission deadline?” Show the missing-information response.
3. **1:35–2:25** Start a fresh chat about hostel accommodation, then ask “How much does it cost for an AC room?” Try a private-record request. Inspect Saved answers and delete the conversation after demonstrating analytics.
4. **2:25–3:20** In AI Lab, classify “exam schedule”. Show the selected epoch, validation gap, class report and confusion matrix. Open the notebook to explain model training.
5. **3:20–4:15** In Admin, inspect activity and votes. Add a temporary FAQ titled “Sample robotics club venue” with answer “Demonstration only. The robotics club meets in Room R.” Search for it, edit it, re-index and remove it.
6. **4:15–5:00** Review evaluation results, the three prompt versions, service status and limitations. Only describe live Gemini output when an actual successful provider response is visible.

## File guide

- Frontend layout, navigation, responsive design, accessible controls and mascot live under frontend/src/main.tsx, style.css and components. Chat, Lab and Admin implement the page workflows. Explorer is defined in main.tsx. API and data-loading utilities live under services and hooks.
- Backend routes and lifecycle are in backend/app/main.py and routes/documents.py. Inspect /docs for request schemas and each REST operation. The database schema is in backend/app/models/db.py.
- Reproduction commands, credentials, local startup, evaluation and deployment are in README.md. Runtime databases, local secrets and dependency directories are intentionally excluded from the handoff.
