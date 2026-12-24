import json
import os
from pathlib import Path
from fastapi import FastAPI, Request, Query, HTTPException
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv

from app.instagram_api import send_private_reply, reply_to_comment

load_dotenv()
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
IG_USER_ID = os.getenv("IG_USER_ID")
RULES_PATH = Path(__file__).resolve().parent.parent / "rules.json"

app = FastAPI()

# Keeps track of comments we already replied to during active runtime
processed_comments = set()


def load_rules() -> dict:
    with open(RULES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def handle_comment_event(comment_id: str, comment_text: str):
    if not comment_id or comment_id in processed_comments:
        return

    rules = load_rules()
    text_upper = comment_text.upper()

    for keyword, response_data in rules.items():
        if keyword.upper() in text_upper:
            processed_comments.add(comment_id)
            print(f"✅ Keyword '{keyword}' matched! Sending replies for comment {comment_id}...")

            # 1. Send the automated Private Reply DM
            if response_data.get("dm_text"):
                send_private_reply(comment_id, response_data["dm_text"])

            # 2. Post the public comment reply
            if response_data.get("public_reply"):
                reply_to_comment(comment_id, response_data["public_reply"])
            break


@app.get("/")
def home():
    return {"status": "Instagram Bot Server is running!"}


@app.get("/webhook")
def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return PlainTextResponse(content=hub_challenge or "", status_code=200)
    raise HTTPException(status_code=403, detail="Verification token mismatch")


@app.post("/webhook")
async def receive_webhook(request: Request):
    payload = await request.json()
    print("🔔 Incoming Webhook:", payload)

    # Parse Instagram comment events
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            if change.get("field") == "comments":
                value = change.get("value", {})
                comment_id = value.get("id")
                comment_text = value.get("text", "")
                commenter_id = value.get("from", {}).get("id")

                # Skip replies posted by the bot's own account
                if IG_USER_ID and commenter_id == IG_USER_ID:
                    continue

                # Run directly so serverless platforms finish sending before returning 200 OK
                handle_comment_event(comment_id, comment_text)

    return {"status": "received"}
