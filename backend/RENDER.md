# Free instance deployment

This branch serves the trained Keras pooling weights with NumPy and uses the quantized ONNX version of all-MiniLM-L6-v2. Training and original metrics remain on main. The smaller encoder may change retrieval scores. The original Gemini comparison describes the full local version.

Use Python 3.11, build with `sh backend/render-build.sh`, and run `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT --workers 1 --limit-concurrency 8`. Configure DATA_DIR=/tmp/unibee and GEMINI_MODEL=gemini-3.1-flash-lite. Use the host's secret settings for GEMINI_API_KEY. Without a key the app returns local evidence. No admin credentials are included. Storage resets when the free service restarts. Only enter public demo questions.

After the build, run pytest with the development test dependencies installed. The deployment regression test compares predicted labels to the original 180 held-out predictions.
