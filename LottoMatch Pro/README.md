# LottoMatch Pro

LottoMatch Pro is a lottery analysis and prediction platform built for tracking your own lucky numbers, comparing them against recent draws, and generating a live-style pattern analysis.

## Features

- Set and store your 19 lucky numbers
- Add historical draw results manually
- Try live result fetching from public lottery sources
- Compare your numbers against recent draws
- Analyze performance and frequency patterns
- Generate prediction suggestions
- Export match data to CSV
- Runs as a Flask web app and is ready for Firebase deployment scaffolding

## Local run

```bash
python -m venv .venv
. .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000

## Firebase Hosting + Cloud Functions deployment

This project is structured for Firebase Hosting + Cloud Functions using your real Firebase project: `lottomatch-pro`.

### Initialize Firebase

```bash
npm install -g firebase-tools
firebase login
firebase init hosting
firebase init functions
firebase deploy
```

### Firebase project config

```json
{
  "projects": {
    "default": "lottomatch-pro"
  }
}
```

This setup lets the frontend be hosted on Firebase while the Python Lotto engine runs through a Cloud Function.

## Notes

Real lottery websites often block automated scraping or change page structure. The application includes a graceful fallback to generated sample data when public sources are unavailable.
