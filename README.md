# YouTube Chat

Ask a question about an English-captioned YouTube video in Chrome. The extension sends the video ID and question to a local FastAPI service. The service retrieves captions, splits them into chunks, creates Gemini embeddings and searches a per-video FAISS index. Gemini answers using retrieved text.

## Install

Use Python 3.12 and Chrome. Run these commands in PowerShell.

```powershell
git clone https://github.com/nayanchellani/Youtube-Chat-extension.git
Set-Location Youtube-Chat-extension
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set GOOGLE_API_KEY in .env to your Gemini API key. Keep it out of the extension. Transcripts and questions can reach Google and may incur charges. Keep the unauthenticated server local and stop it when finished.

1. From the repository root run `.venv/Scripts/python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000`. Open http://localhost:8000/docs to check the routes.
2. Open chrome://extensions, enable Developer mode, click **Load unpacked** and select the **chrome-extension** directory containing manifest.json.
3. Open a YouTube watch page with English captions. Refresh the page after installing. Use the toolbar icon to toggle the widget and ask "What example does the speaker give first?"
4. If initialization fails, check caption availability, the backend terminal, API access and quotas. Restarting the backend clears the in-memory indexes.

## Offline API tests

From the root run `.venv/Scripts/python.exe -m unittest discover -s tests -v`. A minimal test environment only needs fastapi, httpx and python-dotenv. Tests replace the provider chain, exercise both POST routes and check validation, cache isolation and retry behavior.

[MIT license](LICENSE)
