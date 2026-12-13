# UniBee 🐝
**Your Campus. One Buzz.**

A guest campus assistant with a trained Keras intent classifier, local semantic search, optional Gemini quote selection, source inspection, administrator tools and an experiment dashboard. The default campus is ITM School of FutureTech in Kharghar. An independent student project, UniBee summarises the [official school page](https://www.itm.edu/school-of-futuretech/) and [admissions page](https://www.itm.edu/school-of-futuretech/admission/) as checked on 14 December 2026. These entries are a snapshot. Confirm fees and deadlines directly with ITM. The latest live benchmark uses the ITM summaries. The earlier offline benchmark uses a fictional corpus. The models, metrics, evaluation cases and executed notebook are included.

## Start this workspace

Run from the repository root. If the servers are already running, open [UniBee](http://localhost:5181) and [Swagger](http://127.0.0.1:8011/docs). For a fresh setup use the next section first.

Terminal 1

```sh
source .venv/bin/activate
python setup_local.py
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8011
```

Terminal 2

```sh
cd frontend
npm run dev
```

Use the printed localhost URL. The Vite server proxies /api to FastAPI. Allow time for TensorFlow and the embedding model to load. Use one backend worker. Stop each terminal with Ctrl+C. The default username is **admin**. Read ADMIN_PASSWORD from the local hidden .env file created by setup_local.py. That script leaves existing files alone. If using .env.example manually, supply at least 12 characters. Restart FastAPI after configuration changes. Login sessions expire after four hours or a restart.

## Fresh installation

Tested on Apple Silicon with CPython 3.11.6 and Node 23.11. Use Python 3.11 and Node 22.12+ or the tested version. Run in an empty virtual environment. Allow several GB of storage and network access for dependencies and the first MiniLM download.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python setup_local.py
cd frontend
npm ci
npm run build
cd ..
```

For the tested macOS dependency snapshot use backend/macos-py311.lock in place of requirements.txt. The local demo uses an ignored runtime/encoder copy of sentence-transformers/all-MiniLM-L6-v2. A fresh install fetches it from Hugging Face automatically. No Gemini key is needed to use local retrieval.

## Configure and operate

- In .env, set GEMINI_API_KEY and choose a GEMINI_MODEL available to your account from the [model catalog](https://ai.google.dev/gemini-api/docs/models). The key stays on the backend. Restart, then inspect /api/health. A configured key indicates intent to call Gemini. Confirm successful generation in the individual answer status. Requests may incur charges and transmit question history and retrieved text to Google.
- The default settings are **CAMPUS=itm**, **SEED_SAMPLE=false** and **DATA_DIR=runtime/itm**. The original demo is available with SEED_SAMPLE=true and DATA_DIR=runtime/demo. Use CAMPUS=custom and SEED_SAMPLE=false with a fresh directory for an empty collection. Switching the flag alone keeps existing rows. Only publish reviewed public sources. Select Admin, sign in, choose a category, then upload or add a FAQ. Expand a source to inspect extracted content, edit, re-index or delete. Indexing starts on submission. Re-index after changing chunk settings. Existing chat answers retain historical quotations until the corresponding conversation is deleted.
- Defaults are 700 characters per chunk, 100 overlap, top 3 candidates, cosine similarity floor 0.41 and classifier confidence floor 0.65. Keep overlap below chunk size. PROMPT_VERSION accepts 1, 2 or 3. The server stores SQLite and Chroma under DATA_DIR, default runtime. Back up both together with the service stopped. Never publish .env or runtime.
- Guest history uses a browser-local random identifier. Clearing browser storage loses access. Delete conversations from the sidebar first. Stopping generation in the browser cancels the wait. A server request already underway may complete.
- Mobile navigation is in the menu. Try [Chat](http://localhost:5181/#chat), [Explorer](http://localhost:5181/#explore), [AI Lab](http://localhost:5181/#lab) and [Admin](http://localhost:5181/#admin).

## Train and reproduce

The included selected.keras is ready. To rebuild, stop the server and run from the root. These commands replace the corresponding generated files. To explore without replacing them, use the notebook.

```sh
source .venv/bin/activate
python ai/preprocessing/generate.py
python ai/training/train.py
python -m ai.evaluation.run
python -m pytest -q
jupyter notebook ai/notebooks/UniBee.ipynb
```

Restart FastAPI to load the new checkpoint and register metrics. TensorFlow results can vary across hardware. The notebook runs in a temporary workspace. Graphs and predictions for the deployed run are in artifacts/graphs and artifacts/metrics.

For live comparison, obtain a key from [Google AI Studio](https://aistudio.google.com/apikey). In the configured workspace on macOS, double-click Set Up Gemini.command and paste the key at the hidden Terminal prompt. Alternatively run `python configure_gemini.py --terminal` in the activated virtual environment. Restart FastAPI to enable Gemini in chat. Run the comparison with

```sh
python -m ai.evaluation.run --itm --live
```

This sends the same eligible ITM cases through each version, can incur API fees and writes a timestamped directory under artifacts/evaluation_results/live. Compare verified_success_rate, provider_median_ms and reported_tokens in comparison.csv. The end-to-end pass rate includes retrieval fallbacks. Verified success counts only validated Gemini answers matching the expected fragment across the 15 answerable questions. The original baseline remains separate. The normal command disables Gemini and measures the retrieval baseline. Absent provider results are null. Review the returned text with a college representative before drawing conclusions.

## Browser verification

With both servers running, Chrome installed and an ITM or sample database, run from the root. Use a disposable demo instance because the test creates a guest conversation, submits feedback, deletes the conversation and signs in as admin. Signing in replaces an existing admin session.

```sh
cd frontend
npm test
npm run build
node --env-file=../.env smoke.mjs
```

For deployment serve frontend/dist behind an HTTPS reverse proxy, forward /api to a private single-worker FastAPI instance and limit request size at the proxy. The local dev servers are intended for demonstration. Review [limitations](docs/Report.md) before using real data.

## Academic materials

[Report and references](docs/Report.md) · [Seven diagrams](docs/Diagrams.md) · [Rubric and demo checklist](docs/Checklist.md) · [Presentation and viva](docs/Viva.md) · [Executed notebook](ai/notebooks/UniBee.ipynb) · [Evaluation results](artifacts/evaluation_results/results.csv)

[Live Gemini comparison](artifacts/evaluation_results/live/20261213T190731Z-itm/Comparison.md) · Gemini 3.1 Flash-Lite · 14 December 2026

## Presenting UniBee

Open [UniBee](http://localhost:5181/#chat). The chat header lets you switch between ITM School of FutureTech and Sample campus (fictional). Both use the same Gemini configuration and validation. The sample collection is built locally on first use. Each source has separate chat history and search results. Return to ITM after the illustration. The benchmark refers to ITM only. The 30 synthetic feedback examples stay outside analytics.
