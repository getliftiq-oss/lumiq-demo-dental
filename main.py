import os
from pathlib import Path

import anthropic
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse, Response

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")

GRAPH_API_VERSION = "v23.0"

CLAUDE_MODEL = "claude-haiku-4-5-20251001"
CLAUDE_SYSTEM_PROMPT = (Path(__file__).resolve().parent / "system_prompt.txt").read_text(encoding="utf-8")

HANDOFF_MARKER = "[HANDOFF]"

print("WHATSAPP_TOKEN length:", len(os.getenv("WHATSAPP_TOKEN") or ""))

app = FastAPI()

handed_off = set()
conversation_history = {}


def send_message(to: str, text: str) -> httpx.Response:
    token = os.getenv("WHATSAPP_TOKEN")
    phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{phone_number_id}/messages"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }
    try:
        response = httpx.post(url, headers=headers, json=payload)
        print(f"send_message -> {to}: {response.status_code} {response.text}")
        return response
    except httpx.HTTPError as exc:
        print(f"send_message -> {to}: failed ({exc})")
        return None


def format_lead_notification(sender: str, history: list) -> str:
    lines = [f"New lead ready for handoff!", f"Customer: {sender}", "", "--- Conversation ---"]
    for turn in history:
        speaker = "Customer" if turn["role"] == "user" else "Bot"
        lines.append(f"{speaker}: {turn['content']}")
    return "\n".join(lines)


def ask_claude(messages: list) -> str:
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    try:
        response = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=1024,
            system=CLAUDE_SYSTEM_PROMPT,
            messages=messages,
        )
        return response.content[0].text
    except anthropic.APIError as exc:
        print(f"ask_claude failed: {exc}")
        return "Sorry, something went wrong. Please try again shortly."


@app.get("/")
def root():
    return {"status": "ok"}


@app.get("/webhook")
def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return PlainTextResponse(challenge, status_code=200)

    return Response(status_code=403)


@app.post("/webhook")
async def receive_webhook(request: Request):
    body = await request.json()

    for entry in body.get("entry", []):
        for change in entry.get("changes", []):
            messages = change.get("value", {}).get("messages", [])
            for message in messages:
                sender = message.get("from")
                text = message.get("text", {}).get("body")
                print(f"From: {sender} | Message: {text}")

                if not sender or not text:
                    continue
                if sender in handed_off:
                    continue

                history = conversation_history.setdefault(sender, [])
                history.append({"role": "user", "content": text})

                reply = ask_claude(history)
                if HANDOFF_MARKER in reply:
                    reply = reply.replace(HANDOFF_MARKER, "").strip()
                    history.append({"role": "assistant", "content": reply})
                    send_message(sender, reply)
                    handed_off.add(sender)
                    print(f"LEAD READY FOR HANDOFF: {sender}")

                    staff_number = os.getenv("STAFF_NOTIFICATION_NUMBER")
                    if staff_number:
                        send_message(staff_number, format_lead_notification(sender, history))
                else:
                    history.append({"role": "assistant", "content": reply})
                    send_message(sender, reply)

    return Response(status_code=200)
