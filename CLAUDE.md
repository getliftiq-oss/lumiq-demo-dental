# CLAUDE.md — Al Hujjat WhatsApp Sales Bot

## What we're building
A WhatsApp chatbot for Al Hujjat International LLC, an authorized Omantel internet reseller in Oman. The bot talks to inbound customers in their own language, explains Omantel home-internet packages, guides each person to the right package for their needs, and captures qualified leads (handing hot ones to a human). Goal: convert WhatsApp inquiries into internet subscription sales.

## Business context
- Traffic comes from social media (Instagram/TikTok reels, click-to-WhatsApp ads). Customers message us first, so conversations are customer-initiated (free 24h service window).
- Audience is multilingual: Arabic, Bengali, Malayalam/Hindi, Farsi, Tagalog, and English. The bot must detect and reply in the user's language.
- This is also a learning project: the owner intends to later sell similar bots to other businesses, so keep code clean, modular, and reusable.

## Tech stack (decided — do not swap without asking)
- Python + FastAPI (webhook server)
- WhatsApp Cloud API (Meta) for messaging
- Anthropic Claude API for the conversational brain — model: claude-haiku-4-5
- ngrok for local webhook testing
- Railway for deployment (later)
- Supabase/Postgres for persistence (later)
- Secrets live in .env, never hardcoded, never committed

## Architecture
Incoming WhatsApp message -> Meta sends a webhook POST to FastAPI /webhook -> parse sender + text -> call Claude with a system prompt + product knowledge base + conversation history -> send Claude's reply back via the Cloud API. A GET /webhook handles Meta's verification handshake.

## Build roadmap (build strictly in order, do not jump ahead)
- Phase 1: FastAPI skeleton with GET / health check
- Phase 2: GET /webhook verification handshake
- Phase 3: POST /webhook that parses and logs incoming messages
- Phase 4: send_message() echo bot (full loop works)
- Phase 5: Claude brain (system prompt + product knowledge base)
- Phase 6: conversation memory (per-sender history)
- Phase 7: lead capture + human handoff  <-- current
- Phase 8: deploy to Railway
- Phase 9: persistence in Supabase
- Phase 10: go live with the real Omantel number + business verification

## Current status
Phase 7 — lead capture + human handoff. Built: [HANDOFF] marker in Claude's reply triggers a cleaned message to the customer, marks them handed-off (bot stops replying), and sends a lead notification (customer number + full conversation) to a staff WhatsApp number. Pending a live end-to-end test — was blocked by an expired WHATSAPP_TOKEN.

## Working principles
- Keep it minimal. Build only the current phase. Do NOT add features, files, or abstractions ahead of the plan.
- Prefer simple, readable code over clever code.
- After each change, explain in plain language what you did.
- Ask before installing new dependencies or making structural changes.
- Never print or commit secrets. All keys go in .env.

## Key references (non-secret)
- WhatsApp test number: +1 555 651 9132
- WhatsApp phone number ID: 1274879805699594
- .env keys: WHATSAPP_TOKEN, WHATSAPP_PHONE_NUMBER_ID, VERIFY_TOKEN, ANTHROPIC_API_KEY, STAFF_NOTIFICATION_NUMBER
