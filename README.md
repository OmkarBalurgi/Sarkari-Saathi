# सरकारी साथी · Sarkari Saathi

Photograph a government notice, utility bill or form and get a plain-language action plan
in **Marathi** (also Hindi, Tamil, Bengali, English): what it means, exact next steps,
documents to carry, deadlines, scam warnings, a spoken explanation, and voice follow-up questions.

Powered by Google Gemini (multimodal vision, reasoning and structured JSON output).

## Features
- Reads angled photos, stamps, tables and handwriting directly, with no separate OCR step
- Keeps dates, amounts and numbers exactly as printed
- Finds hidden due dates and flags missing details and scam indicators
- Reads the explanation aloud and answers typed or spoken follow-up questions
- Reusable core library, web app and command line tool

## Quick start
```bash
git clone https://github.com/<your-username>/sarkari-saathi.git
cd sarkari-saathi
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then paste your free key from https://aistudio.google.com
streamlit run app.py
```

### Command line
```bash
python -m sarkari_saathi.cli notice.jpg --lang mr --audio explanation.mp3
```

### As a library
```python
from sarkari_saathi import SarkariSaathi
result = SarkariSaathi().analyse(open("notice.jpg", "rb").read(), lang="mr")
print(result.deadlines, result.action_steps)
```

### Docker
```bash
docker build -t sarkari-saathi .
docker run -p 8501:8501 -e GEMINI_API_KEY=your-key sarkari-saathi
```

## Project layout
| Path | Purpose |
|---|---|
| `sarkari_saathi/schema.py` | Pydantic schema Gemini must follow (powers the UI cards) |
| `sarkari_saathi/prompts.py` | Prompts, templated per language |
| `sarkari_saathi/engine.py` | Analyse and follow-up logic, with retries |
| `sarkari_saathi/speech.py` | Text to speech (gTTS) |
| `app.py` | Streamlit web app |
| `tests/` | Offline tests (`pytest`) |

## Add a language
Add one line to `LANGUAGES` in `sarkari_saathi/config.py` (use a code supported by gTTS).
Optionally add UI labels for it in the `UI` dict in `app.py`; English is the fallback.

## Deploying for everyone
Streamlit Community Cloud is the quickest option: connect the repo and add `GEMINI_API_KEY`
under *Secrets*. Because one key serves all users, add rate limiting or a per-user key before
public launch. Never commit `.env`.

## Privacy and limits
Photos are sent to the Gemini API and are not stored by this app. Notices can contain personal data,
so review Google's API data terms before real-world use. This is an AI helper, **not legal advice**:
always confirm dates and amounts with the issuing office.

## Roadmap
More Indian languages, step-by-step welfare and subsidy form filling, offline mode, WhatsApp bot.

## Contributing
Issues and pull requests are welcome. Run `pytest` before submitting. License: MIT.
