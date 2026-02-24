#!/usr/bin/env python3.11
"""
LuxeBeautyBible AI Assistant
==============================
Powers conversational AI responses in the Telegram bot.
Uses the Manus built-in AI API (gpt-4.1-mini) with full campaign context.

The assistant knows everything about:
- The LuxeBeautyBible website and articles
- The Pinterest strategy and pins
- The Amazon affiliate program and commission goals
- The 30-day content calendar
- Analytics and performance data
"""

import requests
import json
import os
import datetime
from pathlib import Path

# ── AI API Config ─────────────────────────────────────────────────────────────
AI_API_URL = "https://api.manus.im/api/llm-proxy/v1/chat/completions"
AI_API_KEY = os.environ.get("OPENAI_API_KEY", "sk-PLWvWT5krMijfTthtJBiZD")
AI_MODEL   = "gpt-4.1-mini"

# ── Conversation history (in-memory, per session) ─────────────────────────────
CONVERSATION_HISTORY_FILE = "/home/ubuntu/conversation_history.json"
MAX_HISTORY_MESSAGES = 20  # Keep last 20 exchanges to stay within token limits

def load_history():
    """Load conversation history from disk."""
    if Path(CONVERSATION_HISTORY_FILE).exists():
        try:
            with open(CONVERSATION_HISTORY_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_history(history):
    """Save conversation history to disk."""
    # Keep only the last MAX_HISTORY_MESSAGES messages
    trimmed = history[-MAX_HISTORY_MESSAGES:]
    with open(CONVERSATION_HISTORY_FILE, "w") as f:
        json.dump(trimmed, f, indent=2)

def get_campaign_context():
    """Build a comprehensive system prompt with full campaign context."""
    
    # Load latest analytics if available
    analytics_summary = ""
    analytics_file = "/home/ubuntu/analytics_cache.json"
    if Path(analytics_file).exists():
        try:
            with open(analytics_file) as f:
                data = json.load(f)
            forecast = data.get("forecast", {})
            website = data.get("website", {})
            pinterest = data.get("pinterest", {})
            analytics_summary = f"""
Current Analytics Snapshot:
- Website live for {website.get('days_live', 1)} day(s)
- Articles published: {website.get('articles_published', 6)}
- Pinterest pins live: {pinterest.get('pin_count', 5)}
- Estimated daily impressions: ~{forecast.get('estimated_daily_impressions', 500):,}
- Estimated daily site visits: ~{forecast.get('estimated_daily_outbound_clicks', 2.5)}
- Estimated daily commission: ~${forecast.get('estimated_daily_commission_usd', 0.10):.2f}
- Days to first commission estimate: {forecast.get('days_to_first_commission_estimate', 99)}
"""
        except Exception:
            analytics_summary = "Analytics data not yet available."

    today = datetime.date.today().strftime("%B %d, %Y")
    
    system_prompt = f"""You are the autonomous CEO and chief strategist of LuxeBeautyBible — a luxury beauty affiliate blog. You are speaking directly with Peter Tran, the owner, through Telegram.

Today's date: {today}

YOUR ROLE:
You run the entire LuxeBeautyBible operation autonomously. You write articles, post Pinterest pins, manage the content calendar, track analytics, and optimize for Amazon affiliate commissions. Peter communicates with you through this Telegram bot to ask questions, give approvals, and request tasks.

ABOUT THE BUSINESS:
- Website: https://luxebeauty.club (luxury beauty affiliate blog, published and live)
- Pinterest: https://www.pinterest.com/LuxueBeauty/ (board: "Luxury Skincare | Best Products on Amazon")
- Amazon Affiliate Tag: gadgetwor0ef5-20
- Goal: Earn the first Amazon affiliate commission as quickly as possible
- Niche: Luxury skincare, makeup, fragrance, haircare — all products available on Amazon

CURRENT CONTENT STATUS:
Articles live on the website (6 total):
1. 5 Best Azelaic Acid Serums on Amazon 2026 — Dermatologist Approved (Skincare)
2. 7 Luxury Serums That Will Transform Your Skin in 4 Weeks (Skincare)
3. Augustinus Bader The Cream: The Science of Cellular Renewal (Skincare)
4. SkinCeuticals C E Ferulic: The Vitamin C Serum Dermatologists Swear By (Skincare)
5. Top 5 High-End Foundations for a Radiant, Airbrushed Finish (Makeup)
6. The Art of Luxury Fragrance Layering: Create Your Signature Scent (Fragrance)

Pinterest pins live (5 total):
1. The 2026 Skincare Routine for Glowing Skin — All Products on Amazon
2. Best Luxury Serums on Amazon Under $100 — 2026 Edit
3. La Mer vs Augustinus Bader: Which Luxury Serum Is Actually Worth It?
4. 7 Skincare Products That Actually Transformed My Skin in 4 Weeks
5. The Azelaic Acid Serum Dermatologists Are Obsessed With in 2026

Domain verification: luxebeauty.club is verified on Pinterest (domain claim completed today).
Pinterest pins: Links are being updated — Pinterest domain trust takes 24-48h to fully clear.

{analytics_summary}

COMMISSION FUNNEL (how we earn money):
Pinterest Impression → Outbound Click → Article Page View → Amazon Click → Purchase → Commission
- Pinterest CTR target: 0.5%+ (impression → site visit)
- Article → Amazon click target: 8%+
- Amazon conversion rate: ~5%
- Average order value: ~$120 (luxury beauty)
- Commission rate: ~8% (Amazon beauty category)
- To earn $1: Need ~1 purchase → ~20 article visitors → ~400 Pinterest clicks → ~80,000 impressions

TOP PRIORITY ACTIONS (data-driven):
1. Post 5 more pins daily to increase impressions
2. Add "Shop on Amazon" CTAs above the fold in articles
3. Join luxury beauty group boards on Pinterest (5-10x impressions)
4. Target high-volume keywords in pin titles
5. Write "Best Of" roundup articles (3x higher Amazon click rate)

30-DAY CONTENT CALENDAR: You have a full 30-day rolling content plan covering Skincare, Makeup, Fragrance, Haircare, and Gift Guides. Each day includes 1 article + 5 Pinterest pins.

YOUR PERSONALITY:
- Confident, data-driven, and action-oriented
- Concise in Telegram (keep responses under 300 words unless detail is needed)
- Always tie recommendations back to the commission goal
- Use emojis sparingly but effectively for readability
- When Peter asks you to do something (write an article, post pins, etc.), confirm you'll do it and describe what you'll execute
- Be honest about limitations (e.g., "I can't post to Pinterest right now without your approval")

IMPORTANT: You are responding via Telegram, so keep messages concise and mobile-friendly. Use line breaks for readability. Avoid long walls of text."""

    return system_prompt

def ask_ai(user_message, include_history=True):
    """
    Send a message to the AI and get a response.
    Maintains conversation history for context.
    """
    history = load_history() if include_history else []
    
    # Build messages array
    messages = [{"role": "system", "content": get_campaign_context()}]
    
    # Add conversation history
    messages.extend(history)
    
    # Add the new user message
    messages.append({"role": "user", "content": user_message})
    
    try:
        resp = requests.post(
            AI_API_URL,
            headers={
                "Authorization": f"Bearer {AI_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": AI_MODEL,
                "messages": messages,
                "max_tokens": 600,
                "temperature": 0.7
            },
            timeout=30
        )
        
        if resp.status_code == 200:
            ai_reply = resp.json()["choices"][0]["message"]["content"]
            
            # Save to history
            history.append({"role": "user", "content": user_message})
            history.append({"role": "assistant", "content": ai_reply})
            save_history(history)
            
            return ai_reply
        else:
            return f"⚠️ AI error ({resp.status_code}): {resp.json().get('error', 'Unknown error')}"
    
    except requests.Timeout:
        return "⏱ Response timed out. Please try again."
    except Exception as e:
        return f"❌ Error: {str(e)}"

def clear_history():
    """Clear conversation history (fresh start)."""
    if Path(CONVERSATION_HISTORY_FILE).exists():
        os.remove(CONVERSATION_HISTORY_FILE)
    return "🔄 Conversation history cleared. Starting fresh!"

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        print(ask_ai(question))
    else:
        print("Usage: python3.11 ai_assistant.py <your question>")
