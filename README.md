# Mirror — Personal Style Studio

A polished Streamlit MVP for Project Mirror, an AI personal style studio. The interface includes a login/signup flow, SQLite database, stylist chat, camera/gallery wardrobe capture, a personal digital avatar, saved looks, and privacy/about pages using the requested berry, plum, and pink palette.

## Included features

- SQLite accounts with PBKDF2 password hashing
- Camera and gallery capture for wardrobe pieces
- Multi-angle 360° avatar lab with front, back, left and right views
- Camera and gallery capture for a personal digital avatar
- User-entered style profile for colour palette, usual clothing size, height, and fit
- AI colour-scan suggestion from an uploaded avatar view; the result remains editable
- Camera/gallery item capture and 360° avatar video upload with playback
- Dedicated Add Item page using camera or gallery capture
- Style Planner with weather and occasion recommendations, event planning, ratings, laundry status, gap analysis, and outfit history
- Colour Lab with complementary, analogous, and neutral colour explanations
- Voice Stylist microphone capture with transcript-based chat fallback
- Optional Gemini AI chat through the OpenAI-compatible Gemini endpoint, with a local fallback when no key is configured
- Local wardrobe persistence per account
- Responsive Mirror visual system using `#bd0b4f`, `#5d0887`, and `#E91E63`

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit in your browser.

### Gemini setup

Copy `.env.example` to `.env`, then add your Gemini API key from Google AI Studio:

```powershell
Copy-Item .env.example .env
notepad .env
```

Set `GEMINI_API_KEY` in `.env`. The default model is `gemini-4-hydrogen`. If the key is empty or unavailable, Mirror continues using its built-in local stylist fallback. The `.env` file is ignored by Git and must never be committed.
