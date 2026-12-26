# District Timed Drop Assistant

A single-user personal browser assistant for [District](https://www.district.in) event drops in **IST (`Asia/Kolkata`)**.

It syncs with HTTPS server time to avoid PC clock drift, opens a persistent local **Google Chrome** profile so you stay logged in, watches the page with a `MutationObserver` (+ `50ms` fallback poll), clicks **Book tickets** using Playwright's native click the instant it becomes enabled, and plays a local Windows chime so you can take over manually.

---

## Requirements

- **Python 3.10+** (added to `PATH`)
- **Google Chrome** installed *(recommended — falls back to Playwright's Chromium if Chrome isn't available)*
- Python packages (listed in `requirements.txt`):
  - `playwright>=1.48.0`
  - `tzdata>=2024.1`

---

## One-Time Setup

1. **Clone the repository:**
   ```bat
   git clone https://github.com/VikasGupta2022/ticketBookingBot.git
   cd ticketBookingBot
   ```

2. **(Recommended) Create & activate a virtual environment:**
   ```bat
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bat
   python -m pip install -r requirements.txt
   ```
   > Using `python -m pip` instead of `pip` avoids Windows Device Guard / Smart App Control errors blocking `pip.exe`.

4. **Only if Google Chrome is NOT installed:**
   ```bat
   python -m playwright install chromium
   ```

---

## Usage

Double-click **`run.bat`** (or run `python main.py`).

### Mode `1` — Open browser to log in / prep profile
Opens a visible Chrome window using a dedicated local `browser_profile/` folder. Log into your District account once, then return to the terminal and press **Enter** to save your session.

### Mode `2` — Timed drop launcher
1. Paste the **District event URL**.
2. Enter the **target drop time in IST** (`HH:MM:SS`, e.g. `20:00:00`), or **leave blank and press Enter** to start watching immediately.
3. Keep the terminal and browser window open. When **Book tickets** is ready, the script clicks it, prints the exact IST timestamp, and plays a sound alert. Complete the queue, seat selection, and payment manually in the browser.

### Built-in Defaults
- **Primary selector:** `button[aria-label="Book tickets"]`
- **Text fallback:** visible enabled buttons/links matching `book tickets`, `book now`, or `join queue`
- **Polling timeout:** `60` seconds
- **Auto-reload:** disabled

---

## Troubleshooting

- **`'pip.exe' was blocked by your organization's Device Guard policy`**  
  Use `python -m pip install -r requirements.txt` instead of `pip install`.
- **Browser fails to launch**  
  Make sure Google Chrome is installed, or run `python -m playwright install chromium`.

---

## Tests

```bat
python -m unittest discover -s tests -v
```

---

## Notes

- Your local login session is stored in `browser_profile/`, which is **git-ignored** and never committed.
- Single-user only: no Telegram alerts, proxies, multi-account support, auto-checkout, or CAPTCHA/anti-bot bypass.
