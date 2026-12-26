District Timed Drop Assistant
============================

A single-user personal browser assistant for District event drops in IST (Asia/Kolkata).
It syncs with server/UTC HTTP time to avoid PC clock drift, uses a persistent Chromium
profile so you stay logged in, watches the page with a MutationObserver, clicks the
"Book tickets" button the instant it becomes enabled, and plays a local sound alert.

Setup (one time)
----------------
1. Install Python 3.10+.
2. (Recommended) Create a virtual environment:
       python -m venv .venv
       .venv\Scripts\activate
3. Install dependencies:
       pip install -r requirements.txt
       playwright install chromium

Usage
-----
Double-click run.bat (or run `python main.py`).

Mode 1 — Open browser to log in / prep
  Opens a visible Chromium window using your saved `browser_profile/` folder.
  Log into your District account once and close/press Enter when done.

Mode 2 — Timed drop launcher
  1. Paste the District event URL.
  2. Enter the target drop time in IST (HH:MM:SS or YYYY-MM-DD HH:MM:SS).
  3. Confirm or customize the button selector (default: button[aria-label="Book tickets"]).
  4. Optional: enable a single page reload if the button hasn't appeared a few seconds after drop time.
  5. Leave the terminal and browser window open. When the button is enabled and clicked,
     you'll hear a chime and see the exact IST timestamp. Complete the queue, seat selection,
     and payment manually in the browser.

Notes
-----
- No Telegram alerts are included.
- Single-user only: no proxies, multi-account scalping, auto-checkout, or CAPTCHA/anti-bot bypass.
