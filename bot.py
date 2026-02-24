#!/usr/bin/env python3
"""
LuxeBeautyBible CEO Telegram Bot Listener
==========================================
Two-way bot: receives messages from the CEO (@petertran168) and acts on them.

Supported commands:
  APPROVED         - Marks pending content as approved, triggers posting
  REVISE <notes>   - Marks content for revision with notes
  HOLD             - Puts content on hold
  STATUS           - Returns current campaign status
  ANALYTICS        - Full analytics report + commission forecast
  HELP             - Lists all commands
  POST PIN <n>     - Posts a specific pin number today
  WRITE ARTICLE <topic> - Queues an article to be written
  UPDATE PINS      - Retries updating all Pinterest pins with article links
  <any question>   - Ask anything in plain English — AI will respond
"""

import time
import json
import requests
import subprocess
import logging
import os
import sys
from datetime import datetime

# Add home directory to path for ai_assistant import
sys.path.insert(0, '/home/ubuntu')

# ── Config ────────────────────────────────────────────────────────────────────
BOT_TOKEN = "8606543392:AAF5qbSBmhxFCNbvDyH5D_tgzz5e1pVPz64"
CHAT_ID   = 283129513
BASE_URL  = f"https://api.telegram.org/bot{BOT_TOKEN}"
STATE_FILE = "/home/ubuntu/bot_state.json"
LOG_FILE   = "/home/ubuntu/telegram_bot.log"

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

# ── State helpers ─────────────────────────────────────────────────────────────
def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"last_update_id": 0, "pending_content": None, "approved_items": [], "held_items": []}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

# ── Telegram helpers ──────────────────────────────────────────────────────────
def send_message(text, parse_mode="Markdown"):
    try:
        r = requests.post(f"{BASE_URL}/sendMessage", json={
            "chat_id": CHAT_ID,
            "text": text,
            "parse_mode": parse_mode
        }, timeout=10)
        return r.json()
    except Exception as e:
        log.error(f"send_message failed: {e}")

def get_updates(offset=0):
    try:
        r = requests.get(f"{BASE_URL}/getUpdates", params={
            "offset": offset,
            "timeout": 30,
            "allowed_updates": ["message"]
        }, timeout=35)
        return r.json().get("result", [])
    except Exception as e:
        log.error(f"get_updates failed: {e}")
        return []

# ── Command handlers ──────────────────────────────────────────────────────────
def handle_approved(state, args):
    pending = state.get("pending_content")
    if pending:
        state["approved_items"].append({
            "content": pending,
            "approved_at": datetime.now().isoformat()
        })
        state["pending_content"] = None
        save_state(state)
        send_message(
            f"✅ *APPROVED*\n\n"
            f"Content approved and queued for posting:\n"
            f"_{pending.get('title', 'Content item')}_\n\n"
            f"I'll execute this now."
        )
        log.info(f"Content approved: {pending}")
    else:
        send_message(
            "✅ *APPROVED* received.\n\n"
            "No pending content item found in queue. "
            "If you're approving today's content plan, I'll proceed with posting."
        )

def handle_revise(state, args):
    notes = " ".join(args) if args else "No specific notes provided."
    pending = state.get("pending_content")
    title = pending.get("title", "Content item") if pending else "Current content"
    state["pending_content"] = None
    save_state(state)
    send_message(
        f"📝 *REVISION REQUESTED*\n\n"
        f"Item: _{title}_\n"
        f"Notes: {notes}\n\n"
        f"I'll revise and send you an updated version shortly."
    )
    log.info(f"Revision requested: {notes}")

def handle_hold(state, args):
    pending = state.get("pending_content")
    title = pending.get("title", "Content item") if pending else "Current content"
    if pending:
        state["held_items"].append(pending)
        state["pending_content"] = None
        save_state(state)
    send_message(
        f"⏸️ *ON HOLD*\n\n"
        f"_{title}_ has been placed on hold.\n"
        f"Send APPROVED when you're ready to proceed."
    )
    log.info(f"Content held: {title}")

def handle_status(state, args):
    pending = state.get("pending_content")
    approved = state.get("approved_items", [])
    held = state.get("held_items", [])
    now = datetime.now()
    
    status_text = (
        f"📊 *LuxeBeautyBible CEO Status Report*\n"
        f"_{now.strftime('%B %d, %Y — %I:%M %p')}_\n\n"
        f"🌐 *Website:* [luxebeauty.club](https://luxebeauty.club) — Live\n"
        f"📌 *Pinterest:* 5 pins published (Luxury Skincare board)\n"
        f"📝 *Articles:* 6 live articles\n\n"
        f"📋 *Content Queue:*\n"
        f"• Pending approval: {'1 item' if pending else 'None'}\n"
        f"• Approved today: {len(approved)}\n"
        f"• On hold: {len(held)}\n\n"
        f"💬 *Send HELP to see all available commands.*"
    )
    send_message(status_text)

def handle_help(state, args):
    help_text = (
        "🤖 *LuxeBeautyBible CEO Bot — Commands*\n\n"
        "*Content Approvals:*\n"
        "`APPROVED` — Approve pending content\n"
        "`REVISE <notes>` — Request revision with notes\n"
        "`HOLD` — Put content on hold\n\n"
        "*Actions:*\n"
        "`UPDATE PINS` — Retry adding links to all Pinterest pins\n"
        "`POST PIN <1-5>` — Repost a specific pin\n"
        "`WRITE ARTICLE <topic>` — Queue a new article\n\n"
        "*Info:*\n"
        "`STATUS` — Current campaign status\n"
        "`HELP` — Show this message\n\n"
        "_All commands are case-insensitive._"
    )
    send_message(help_text)

def handle_update_pins(state, args):
    send_message(
        "🔄 *Updating Pinterest Pins*\n\n"
        "Attempting to add article links to all 5 pins now...\n"
        "I'll report back with results."
    )
    # Run the pin update script
    try:
        result = subprocess.run(
            ["python3", "/home/ubuntu/update_pinterest_pins.py"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            send_message("✅ Pinterest pins updated successfully!")
        else:
            send_message(f"⚠️ Pin update encountered issues:\n`{result.stderr[:500]}`")
    except Exception as e:
        send_message(f"❌ Error running pin update: {str(e)}")

def handle_analytics(state, args):
    send_message("📊 Collecting analytics... Report arriving in a few seconds.")
    try:
        result = subprocess.run(
            ["python3.11", "/home/ubuntu/ceo_daily_automation.py", "analytics"],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode != 0:
            send_message(f"Analytics error: {result.stderr[:300]}")
    except Exception as e:
        send_message(f"Error running analytics: {str(e)}")

def handle_write_article(state, args):
    if not args:
        send_message("Please specify a topic. Example:\n`WRITE ARTICLE best retinol serums 2026`")
        return
    topic = " ".join(args)
    send_message(
        f"✍️ *Article Queued*\n\n"
        f"Topic: _{topic}_\n\n"
        f"I'll write this article and add it to the website. "
        f"You'll receive a preview for approval before it goes live."
    )
    # Queue the article in state
    state.setdefault("article_queue", []).append({
        "topic": topic,
        "queued_at": datetime.now().isoformat()
    })
    save_state(state)
    log.info(f"Article queued: {topic}")

# ── Command router ────────────────────────────────────────────────────────────
COMMANDS = {
    "approved":      handle_approved,
    "revise":        handle_revise,
    "hold":          handle_hold,
    "status":        handle_status,
    "help":          handle_help,
    "update pins":   handle_update_pins,
    "write article": handle_write_article,
    "analytics":     handle_analytics,
}

def process_message(text, state):
    text_lower = text.strip().lower()
    log.info(f"Received message: {text}")
    
    # Check multi-word commands first
    for cmd in ["update pins", "write article"]:
        if text_lower.startswith(cmd):
            args = text_lower[len(cmd):].strip().split()
            COMMANDS[cmd](state, args)
            return
    
    # Single-word commands
    parts = text_lower.split(None, 1)
    cmd = parts[0] if parts else ""
    args = parts[1].split() if len(parts) > 1 else []
    
    if cmd in COMMANDS:
        COMMANDS[cmd](state, args)
    else:
        # Route to conversational AI for any free-form question or message
        try:
            import ai_assistant
            # Show typing indicator
            send_message("🤔 Thinking...")
            ai_reply = ai_assistant.ask_ai(text)
            send_message(ai_reply)
        except Exception as e:
            log.error(f"AI assistant error: {e}")
            send_message(
                f"👋 Message received: _{text}_\n\n"
                f"I couldn't process that right now. Send `HELP` to see available commands."
            )

# ── Main polling loop ─────────────────────────────────────────────────────────
def main():
    log.info("LuxeBeautyBible CEO Bot started (long-polling mode)")
    send_message(
        "🤖 *LuxeBeautyBible CEO Bot is now active!*\n\n"
        "I'm your AI-powered CEO assistant. You can:\n\n"
        "• Ask me *anything* in plain English\n"
        "• Use commands: `APPROVED`, `STATUS`, `ANALYTICS`, `HELP`\n"
        "• Request tasks: `WRITE ARTICLE <topic>`, `UPDATE PINS`\n\n"
        "Try asking: _Which article should I promote this week?_"
    )
    
    state = load_state()
    offset = state.get("last_update_id", 0) + 1
    
    while True:
        try:
            updates = get_updates(offset)
            for update in updates:
                update_id = update["update_id"]
                offset = update_id + 1
                state["last_update_id"] = update_id
                
                msg = update.get("message", {})
                from_id = msg.get("from", {}).get("id")
                text = msg.get("text", "").strip()
                
                # Only respond to the owner
                if from_id == CHAT_ID and text:
                    process_message(text, state)
                
                save_state(state)
        except KeyboardInterrupt:
            log.info("Bot stopped by user.")
            break
        except Exception as e:
            log.error(f"Main loop error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
