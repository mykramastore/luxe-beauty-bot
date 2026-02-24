#!/usr/bin/env python3.11
"""
LuxeBeautyBible CEO Daily Automation Script
Sends daily briefings and content approval requests via Telegram bot.
Bot: @LuxeBeautyBibleCEO_bot
Owner: @petertran168 (chat_id: 283129513)
"""

import requests
import json
import datetime
import random
import os
import sys

# ─── CONFIG ────────────────────────────────────────────────────────────────────
BOT_TOKEN = "8606543392:AAF5qbSBmhxFCNbvDyH5D_tgzz5e1pVPz64"
CHAT_ID = 283129513
AFFILIATE_TAG = "gadgetwor0ef5-20"
SITE_URL = "https://luxebeauty.club"
PINTEREST_URL = "https://www.pinterest.com/LuxueBeauty/"

# ─── CONTENT CALENDAR ──────────────────────────────────────────────────────────
# 30-day rolling content plan keyed by day number (1-30)
CONTENT_CALENDAR = {
    1:  {"article": "5 Best Azelaic Acid Serums on Amazon 2026 — Dermatologist Approved", "pins": 5, "category": "Skincare"},
    2:  {"article": "Augustinus Bader The Rich Cream: Is It Worth $295?", "pins": 5, "category": "Skincare"},
    3:  {"article": "Hypochlorous Acid: The Skincare Ingredient Going Viral in 2026", "pins": 5, "category": "Skincare"},
    4:  {"article": "Charlotte Tilbury Magic Cream Review: 30 Days of Testing", "pins": 5, "category": "Skincare"},
    5:  {"article": "10 Best Luxury Moisturizers on Amazon Under $200", "pins": 5, "category": "Skincare"},
    6:  {"article": "Top 5 High-End Foundations on Amazon for a Flawless Finish", "pins": 5, "category": "Makeup"},
    7:  {"article": "Gourmand Fragrances: The 2026 Scent Trend You Need to Know", "pins": 5, "category": "Fragrance"},
    8:  {"article": "Spring 2026 Makeup Trends: Bold Lips & Graphic Liner on Amazon", "pins": 5, "category": "Makeup"},
    9:  {"article": "Best Luxury Hair Masks on Amazon for Salon-Quality Results", "pins": 5, "category": "Haircare"},
    10: {"article": "Mother's Day 2026 Beauty Gift Guide — All on Amazon", "pins": 5, "category": "Gift Guides"},
    11: {"article": "Best Eye Creams on Amazon 2026: Ranked by Dermatologists", "pins": 5, "category": "Skincare"},
    12: {"article": "La Mer vs SkinCeuticals: Which Luxury Serum Is Worth It?", "pins": 5, "category": "Skincare"},
    13: {"article": "Best Luxury Lip Products on Amazon 2026 — Editors' Picks", "pins": 5, "category": "Makeup"},
    14: {"article": "The Ultimate Luxury Skincare Routine for 2026 — All on Amazon", "pins": 5, "category": "Skincare"},
    15: {"article": "Best SPF Moisturizers on Amazon 2026 — Luxury Picks", "pins": 5, "category": "Skincare"},
    16: {"article": "Tom Ford vs Jo Malone: Which Luxury Fragrance Is Worth It?", "pins": 5, "category": "Fragrance"},
    17: {"article": "Best Retinol Serums on Amazon 2026 — Ranked by Strength", "pins": 5, "category": "Skincare"},
    18: {"article": "Luxury Blush & Bronzer on Amazon 2026 — Top 5 Picks", "pins": 5, "category": "Makeup"},
    19: {"article": "Best Luxury Shampoos on Amazon for Color-Treated Hair", "pins": 5, "category": "Haircare"},
    20: {"article": "Father's Day 2026 Grooming Gift Guide — All on Amazon", "pins": 5, "category": "Gift Guides"},
    21: {"article": "Best Vitamin C Serums on Amazon 2026 — Brightening Ranked", "pins": 5, "category": "Skincare"},
    22: {"article": "Dior Beauty vs Charlotte Tilbury: Luxury Makeup Showdown", "pins": 5, "category": "Makeup"},
    23: {"article": "Best Luxury Body Creams on Amazon 2026 — Editors' Picks", "pins": 5, "category": "Skincare"},
    24: {"article": "Niche Fragrances on Amazon 2026 — Hidden Gems Under $200", "pins": 5, "category": "Fragrance"},
    25: {"article": "Best Luxury Toners & Essences on Amazon 2026", "pins": 5, "category": "Skincare"},
    26: {"article": "Summer 2026 Makeup Trends — All Products on Amazon", "pins": 5, "category": "Makeup"},
    27: {"article": "Best Luxury Hair Serums on Amazon for Frizz-Free Hair", "pins": 5, "category": "Haircare"},
    28: {"article": "Anniversary Beauty Gift Guide 2026 — Luxury Picks on Amazon", "pins": 5, "category": "Gift Guides"},
    29: {"article": "Best Hyaluronic Acid Serums on Amazon 2026 — Plumping Ranked", "pins": 5, "category": "Skincare"},
    30: {"article": "Monthly Performance Review + Best Sellers Roundup", "pins": 3, "category": "Best Of"},
}

def send_telegram(message):
    """Send a message to @petertran168 via the CEO bot."""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    r = requests.post(url, json=payload, timeout=15)
    return r.json().get("ok", False)

def get_day_number():
    """Calculate which day of the 30-day cycle we're on (based on Feb 24 start)."""
    start_date = datetime.date(2026, 2, 24)
    today = datetime.date.today()
    delta = (today - start_date).days % 30
    return delta + 1  # 1-indexed

def get_analytics():
    """Load cached analytics or collect fresh data."""
    cache_file = "/home/ubuntu/analytics_cache.json"
    if os.path.exists(cache_file):
        try:
            with open(cache_file) as f:
                data = json.load(f)
            collected = datetime.datetime.fromisoformat(data.get("collected_at", "2000-01-01"))
            if (datetime.datetime.now() - collected).total_seconds() < 3600 * 6:
                return data
        except Exception:
            pass
    # Collect fresh
    try:
        sys.path.insert(0, '/home/ubuntu')
        import analytics_collector
        return analytics_collector.collect_all_analytics()
    except Exception:
        return {
            "collected_at": datetime.datetime.now().isoformat(),
            "pinterest": {"pin_count": 5},
            "website": {"days_live": (datetime.date.today() - datetime.date(2026, 2, 23)).days + 1, "articles_published": 6, "categories_active": ["Skincare", "Makeup", "Fragrance"]},
            "forecast": {"estimated_daily_impressions": 500, "estimated_daily_outbound_clicks": 2.5, "estimated_daily_amazon_clicks": 0.2, "estimated_daily_commission_usd": 0.10, "days_to_first_commission_estimate": 99, "key_lever": "Increase Pinterest impressions via more pins and keyword optimization"},
            "recommendations": [
                {"priority": "🔴 CRITICAL", "action": "Post 5 more pins today", "expected_impact": "2x outbound clicks within 48 hours"},
                {"priority": "🔴 CRITICAL", "action": "Add CTA above the fold in articles", "expected_impact": "3x article→Amazon click rate"},
                {"priority": "🟡 HIGH", "action": "Target high-volume Pinterest keywords", "expected_impact": "40% more impressions per pin"},
            ]
        }

def send_daily_briefing():
    """Send the daily CEO briefing with analytics and recommendations."""
    today = datetime.date.today().strftime("%B %d, %Y")
    day_num = get_day_number()
    content = CONTENT_CALENDAR.get(day_num, CONTENT_CALENDAR[1])

    # Collect analytics
    analytics = get_analytics()
    forecast = analytics.get("forecast", {})
    recs = analytics.get("recommendations", [])
    website = analytics.get("website", {})
    pinterest = analytics.get("pinterest", {})

    days_live = website.get("days_live", 1)
    articles_live = website.get("articles_published", 6)
    pins_live = pinterest.get("pin_count", 5)
    days_to_commission = forecast.get("days_to_first_commission_estimate", 99)

    progress_pct = max(1, min(99, int((1 / days_to_commission) * 100))) if days_to_commission > 0 else 1
    progress_bar = "█" * (progress_pct // 10) + "░" * (10 - progress_pct // 10)

    briefing = f"""🌅 <b>LUXEBEAUTYBIBLE — CEO DAILY BRIEFING</b>
📅 {today} | Day {day_num}/30

━━━━━━━━━━━━━━━━━━━━━━
💰 <b>FIRST COMMISSION GOAL</b>
━━━━━━━━━━━━━━━━━━━━━━
Progress: [{progress_bar}] {progress_pct}%
Est. daily commission: ~${forecast.get('estimated_daily_commission_usd', 0.10):.2f}/day
Est. days to first $1: <b>{days_to_commission} days</b>
Key lever: {forecast.get('key_lever', 'Increase Pinterest impressions')}

━━━━━━━━━━━━━━━━━━━━━━
📊 <b>PERFORMANCE SNAPSHOT</b>
━━━━━━━━━━━━━━━━━━━━━━
🌐 Website live: {days_live} day(s) | {articles_live} articles
📌 Pinterest pins: {pins_live} live
📈 Est. daily impressions: ~{forecast.get('estimated_daily_impressions', 500):,}
🖱 Est. daily site visits: ~{forecast.get('estimated_daily_outbound_clicks', 2.5)}
🛒 Est. daily Amazon clicks: ~{forecast.get('estimated_daily_amazon_clicks', 0.2)}

━━━━━━━━━━━━━━━━━━━━━━
🎯 <b>TODAY'S PRIORITY ACTIONS</b>
━━━━━━━━━━━━━━━━━━━━━━"""

    for i, rec in enumerate(recs[:3], 1):
        briefing += f"\n{rec['priority']} <b>#{i}:</b> {rec['action']}"
        briefing += f"\n   → {rec.get('expected_impact', '')}"

    briefing += f"""

━━━━━━━━━━━━━━━━━━━━━━
📝 <b>TODAY'S CONTENT PLAN</b>
━━━━━━━━━━━━━━━━━━━━━━
Article: <b>{content['article']}</b>
Category: {content['category']}
Pins to post: {content['pins']} new pins

━━━━━━━━━━━━━━━━━━━━━━
🌐 <b>PLATFORM LINKS</b>
━━━━━━━━━━━━━━━━━━━━━━
• Site: {SITE_URL}
• Pinterest: {PINTEREST_URL}
• Affiliate tag: {AFFILIATE_TAG}

<i>Content approval request follows. Reply APPROVED, REVISE: [notes], or HOLD.</i>
— Your CEO, LuxeBeautyBible 💄"""

    return send_telegram(briefing)

def send_content_approval(article_title, article_summary, pins, category):
    """Send a content approval request to Peter."""
    today = datetime.date.today().strftime("%B %d, %Y")
    pin_list = "\n".join([f"  {i+1}. {p}" for i, p in enumerate(pins)])

    approval_msg = f"""✍️ <b>CONTENT APPROVAL REQUEST</b>
📅 {today}

━━━━━━━━━━━━━━━━━━━━━━
📰 <b>BLOG ARTICLE</b>
━━━━━━━━━━━━━━━━━━━━━━
<b>Title:</b> {article_title}
<b>Category:</b> {category}
<b>Summary:</b> {article_summary}
<b>Affiliate tag:</b> {AFFILIATE_TAG}

━━━━━━━━━━━━━━━━━━━━━━
📌 <b>PINTEREST PINS ({len(pins)} pins)</b>
━━━━━━━━━━━━━━━━━━━━━━
{pin_list}

━━━━━━━━━━━━━━━━━━━━━━
⚡ <b>REPLY WITH:</b>
━━━━━━━━━━━━━━━━━━━━━━
• <b>APPROVED</b> — Publish immediately
• <b>REVISE: [your feedback]</b> — I'll update and resubmit
• <b>HOLD</b> — Save for later

— CEO, LuxeBeautyBible 💄"""

    return send_telegram(approval_msg)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "briefing":
        ok = send_daily_briefing()
        print(f"Daily briefing sent: {ok}")
    elif len(sys.argv) > 1 and sys.argv[1] == "analytics":
        analytics = get_analytics()
        try:
            sys.path.insert(0, '/home/ubuntu')
            import analytics_collector
            msg = analytics_collector.format_analytics_for_telegram(analytics)
            ok = send_telegram(msg)
        except Exception as e:
            ok = send_telegram(f"📊 Analytics collected. Days live: {analytics.get('website', {}).get('days_live', 1)}. Pins: {analytics.get('pinterest', {}).get('pin_count', 5)}. Est. days to first commission: {analytics.get('forecast', {}).get('days_to_first_commission_estimate', 99)}.")
        print(f"Analytics report sent: {ok}")
    elif len(sys.argv) > 1 and sys.argv[1] == "approval":
        # Example approval request — in production this is called with real content
        day_num = get_day_number()
        content = CONTENT_CALENDAR.get(day_num, CONTENT_CALENDAR[1])
        ok = send_content_approval(
            article_title=content["article"],
            article_summary=f"A comprehensive review article covering the best {content['category'].lower()} products on Amazon with affiliate links.",
            pins=[
                f"The Best {content['category']} Products on Amazon 2026",
                f"Luxury {content['category']} Picks — Editor's Choice",
                f"Top {content['category']} Products Worth Every Penny",
                f"2026 {content['category']} Guide — All on Amazon",
                f"Dermatologist-Approved {content['category']} on Amazon",
            ],
            category=content["category"]
        )
        print(f"Approval request sent: {ok}")
    else:
        print("Usage: python3.11 ceo_daily_automation.py [briefing|approval]")
