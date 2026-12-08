import os
import requests
from dotenv import load_dotenv

load_dotenv()

IG_ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN")
IG_USER_ID = os.getenv("IG_USER_ID")
# Instagram API with Unified Login uses graph.facebook.com
BASE_URL = "https://graph.facebook.com"


def send_private_reply(comment_id: str, message_text: str):
    """Sends a 1-time Private Reply DM to the user who left the comment."""
    url = f"{BASE_URL}/{IG_USER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {IG_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "recipient": {"comment_id": comment_id},
        "message": {"text": message_text},
    }
    response = requests.post(url, headers=headers, json=payload, timeout=10)
    print("📩 Private Reply Status:", response.status_code, response.text)
    return response.json()


def reply_to_comment(comment_id: str, reply_text: str):
    """Posts a public reply underneath the user's comment."""
    url = f"{BASE_URL}/{comment_id}/replies"
    headers = {"Authorization": f"Bearer {IG_ACCESS_TOKEN}"}
    payload = {"message": reply_text}
    response = requests.post(url, headers=headers, json=payload, timeout=10)
    print("💬 Public Reply Status:", response.status_code, response.text)
    return response.json()