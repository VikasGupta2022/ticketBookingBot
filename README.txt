District Timed Drop Assistant
============================

A single-user personal browser assistant for District event drops in IST (Asia/Kolkata).
It syncs with HTTPS server time to avoid PC clock drift, uses a persistent local Google Chrome
profile so you stay logged in, watches the page with a MutationObserver, clicks the
"Book tickets" button the instant it becomes enabled using Playwright's native click, and
plays a local Windows sound alert.

Requirements
------------
- Windows 10/11 (also works on macOS/Linux without winsound)
- Python 3.10+ (with python added to PATH)
- Google Chrome installed (recommended; falls back to Playwright Chromium if needed)
- Python packages (in requirements.txt):
    - playwright>=1.48.0
    - tzdata>=2024.1

Setup (one time)
----------------
1. Clone or download this repository:
       git clone https://github.com/VikasGupta2022/ticketBookingBot.git
       cd ticketBookingBot

2. (Recommended) Create and activate a virtual environment:
       python -m venv .venv
       .venv\Scripts\activate

3. Install Python dependencies (using `python -m pip` avoids Windows Device Guard
   blocking pip.exe):
       python -m pip install -r requirements.txt

4. Only if you do NOT have Google Chrome installed:
       python -m playwright install chromium

Usage
-----
Double-click `run.bat` (or run `python main.py`).

Mode 1 — Open browser to log in / prep profile
  Opens a visible Google Chrome window using your saved `browser_profile/` folder.
  Log into your District account once, then press Enter in the terminal to save and close.

Mode 2 — Timed drop launcher
  1. Paste the District event URL.
  2. Enter the target drop time in IST (HH:MM:SS, e.g. 20:00:00), or leave blank and
     press Enter to watch immediately.
  3. Leave the terminal and browser window open. When the "Book tickets" button is ready,
     the script clicks it via Playwright's native click, prints the exact IST timestamp,
     and plays a chime. Complete the queue, seat selection, and payment manually.

Defaults
--------
- Button selector : button[aria-label="Book tickets"]
  (with visible text fallback: "book tickets", "book now", "join queue")
- Timeout         : 60 seconds
- Auto-reload     : Disabled

Troubleshooting
---------------
- "`pip.exe` was blocked by your organization's Device Guard policy":
  Always run `python -m pip install -r requirements.txt` instead of `pip install`.
- Button not matched on a specific event:
  Update `DEFAULT_SELECTOR` or `textFallbacks` in `main.py`.

Running Tests
-------------
    python -m unittest discover -s tests -v

Notes
-----
- `browser_profile/` contains your local login session and is ignored by `.gitignore`.
- No Telegram alerts are included.
- Single-user only: no proxies, multi-account scalping, auto-checkout, or CAPTCHA/anti-bot bypass.
