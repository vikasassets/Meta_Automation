# Instagram Comment-to-DM Automation Bot

A lightweight, self-hosted alternative to third-party Instagram automation tools (like ManyChat), built from scratch with **Python** and **FastAPI**. It listens for live Instagram comment events via Meta Webhooks, matches comments against custom keywords in `rules.json`, and automatically sends both a Private Reply DM and a public comment reply.

## Features

- **Real-Time Webhook Listener:** Verifies Meta's `GET /webhook` handshake and processes incoming `POST /webhook` comment events.
- **Keyword-Triggered Automation:** Matches incoming comments (case-insensitive) against configurable keyword rules.
- **Dual Reply Engine:** Sends a one-time Private Reply DM alongside a public reply directly under the user's comment.
- **Config-Driven Rules:** Manage keywords, replies, and links in `rules.json` without modifying application code.
- **Duplicate Protection:** Tracks processed comment IDs to prevent duplicate replies during active runtime.
- **Serverless-Ready:** Configured for zero-config deployment on Vercel or containerized platforms like Render and Railway.

## Tech Stack

- **Backend:** Python 3.10+, FastAPI, Uvicorn
- **HTTP & Config:** Requests, python-dotenv
- **API Integration:** Meta Graph API (`graph.facebook.com`) using Instagram API with Unified Login (System-User Access Token)
- **Deployment:** Vercel (or Render / Railway)

## Project Structure

```text
Insta_bot/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI server, webhook routes, keyword matching
│   └── instagram_api.py     # Outgoing Meta Graph API calls (DM & public replies)
├── .gitignore
├── requirements.txt
├── rules.json               # Keyword-to-response mapping
└── README.md
```

## Configuration (`rules.json`)

Add or update automation triggers in `rules.json`:

```json
{
  "GUIDE": {
    "public_reply": "Just sent it to your DMs!",
    "dm_text": "Hey! Here is the free guide you asked for: [https://your-link.com](https://your-link.com)"
  },
  "LINK": {
    "public_reply": "Check your inbox!",
    "dm_text": "Here is the link you requested: [https://your-link.com](https://your-link.com)"
  }
}
```

## Local Setup

1. **Clone the repository:**

   ```bash
   git clone [https://github.com/YOUR_USERNAME/insta-bot.git](https://github.com/YOUR_USERNAME/insta-bot.git)
   cd insta-bot
   ```

2. **Create and activate a virtual environment:**

   ```bash
   python -m venv venv
   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Create a `.env` file in the root directory:**

   ```env
   VERIFY_TOKEN=your_custom_webhook_verify_token
   IG_ACCESS_TOKEN=your_meta_system_user_access_token
   IG_USER_ID=your_numeric_instagram_account_id
   ```

5. **Run the server locally:**
   ```bash
   uvicorn app.main:app --reload
   ```
   Expose port `8000` with `ngrok` (`ngrok http 8000`) and point your Meta App's Webhook Callback URL to `https://<your-ngrok-url>/webhook`.

## Deployment (Vercel)

1. Push the repository to GitHub (ensure `.env` is ignored).
2. Import the repository at [vercel.com/new](https://vercel.com/new) (Vercel detects `app/main.py` and `requirements.txt` automatically).
3. Add `VERIFY_TOKEN`, `IG_ACCESS_TOKEN`, and `IG_USER_ID` under **Project Settings → Environment Variables**.
4. Update the Meta Developer Dashboard Webhook Callback URL to:
   ```text
   https://<your-project>.vercel.app/webhook
   ```
5. Subscribe to the `comments` and `messages` webhook fields.
