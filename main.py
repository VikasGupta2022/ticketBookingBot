"""District Timed Drop Assistant — single-user Playwright CLI."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import time
from urllib.parse import urlparse

from time_sync import (
    estimate_clock_offset_seconds,
    format_countdown,
    format_ist_ms,
    parse_ist_target,
    synced_now_ist,
)

VERSION = "1.0.0"
DEFAULT_SELECTOR = 'button[aria-label="Book tickets"]'
PROFILE_DIR = Path(__file__).resolve().parent / "browser_profile"

# JavaScript injected into the page right before the drop time.
# Uses MutationObserver for immediate reaction on DOM/attribute changes,
# with a lightweight 50ms fallback poll.
OBSERVER_SCRIPT_TEMPLATE = r"""
(config) => new Promise((resolve) => {
  const { selector, textFallbacks, timeoutMs, fallbackPollMs } = config;
  const start = performance.now();
  let done = false;
  let observer = null;
  let timer = null;

  function finish(result) {
    if (done) return;
    done = true;
    if (observer) observer.disconnect();
    if (timer) clearInterval(timer);
    resolve(result);
  }

  function isReady(el) {
    if (!el) return false;
    if (el.disabled) return false;
    if (el.getAttribute && el.getAttribute("aria-disabled") === "true") return false;
    const rect = el.getBoundingClientRect ? el.getBoundingClientRect() : null;
    if (rect && (rect.width === 0 || rect.height === 0)) return false;
    return true;
  }

  function findReadyButton() {
    if (selector) {
      const el = document.querySelector(selector);
      if (isReady(el)) return { el, matchedBy: "css-selector" };
    }

    if (Array.isArray(textFallbacks) && textFallbacks.length > 0) {
      const candidates = document.querySelectorAll('button, a, [role="button"]');
      for (const el of candidates) {
        if (!isReady(el)) continue;
        const text = (el.innerText || el.textContent || "").replace(/\s+/g, " ").trim().toLowerCase();
        if (textFallbacks.includes(text)) {
          return { el, matchedBy: `text:${text}` };
        }
      }
    }

    return null;
  }

  function tryClick(source) {
    const match = findReadyButton();
    if (!match) return false;
    document.querySelectorAll('[data-dda-target="1"]').forEach((node) => {
      node.removeAttribute("data-dda-target");
    });
    match.el.setAttribute("data-dda-target", "1");
    match.el.scrollIntoView({ block: "center", behavior: "instant" });
    finish({
      found: true,
      source,
      matchedBy: match.matchedBy,
      tag: match.el.tagName,
      text: (match.el.innerText || match.el.textContent || "").replace(/\s+/g, " ").trim().slice(0, 60),
      elapsedMs: Math.round(performance.now() - start),
      isoTime: new Date().toISOString(),
    });
    return true;
  }

  if (tryClick("immediate")) return;

  observer = new MutationObserver(() => {
    tryClick("mutation-observer");
  });

  observer.observe(document.documentElement || document.body, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ["disabled", "aria-disabled", "class", "style"],
  });

  timer = setInterval(() => {
    if (tryClick("fallback-poll")) return;
    if (performance.now() - start >= timeoutMs) {
      finish({
        found: false,
        source: "timeout",
        elapsedMs: Math.round(performance.now() - start),
        isoTime: new Date().toISOString(),
      });
    }
  }, fallbackPollMs);
})
"""


def print_banner(offset_seconds: float, sync_source: str | None) -> None:
    print("+-----------------------------------------------+")
    print(f"|   District Timed Drop Assistant  v{VERSION}       |")
    print("|   Single-user browser launcher (IST synced)   |")
    print("+-----------------------------------------------+")
    now = synced_now_ist(offset_seconds)
    print(f"Current IST time : {format_ist_ms(now)}")
    if sync_source:
        sign = "+" if offset_seconds >= 0 else ""
        print(f"Clock offset     : {sign}{offset_seconds:.2f}s (via {urlparse(sync_source).netloc})")
    else:
        print("Clock offset     : unavailable (using local system clock)")
    print()


def play_alert(success: bool) -> None:
    """Play a local audible alert on Windows; silently ignore on other platforms."""
    try:
        import winsound

        if success:
            winsound.Beep(1046, 180)
            winsound.Beep(1318, 220)
        else:
            winsound.Beep(440, 350)
    except Exception:
        print("\a", end="", flush=True)


def validate_url(raw: str) -> str:
    url = raw.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Invalid URL '{raw}'. Include https://...")
    return url


def prompt_url(default: str = "https://www.district.in/") -> str:
    while True:
        raw = input(f"Enter event URL [{default}]: ").strip()
        candidate = raw or default
        try:
            return validate_url(candidate)
        except ValueError as exc:
            print(f"  {exc}")


def prompt_positive_int(label: str, default: int) -> int:
    while True:
        raw = input(f"{label} [{default}]: ").strip()
        if not raw:
            return default
        try:
            val = int(raw)
            if val > 0:
                return val
        except ValueError:
            pass
        print("  Please enter a positive whole number.")


def prompt_yes_no(label: str, default: bool = False) -> bool:
    hint = "Y/n" if default else "y/N"
    raw = input(f"{label} [{hint}]: ").strip().lower()
    if not raw:
        return default
    return raw in ("y", "yes", "1")


def prompt_target_time(offset_seconds: float):
    while True:
        raw = input(
            "Enter target drop time in IST (HH:MM:SS, or leave blank and press Enter for now): "
        ).strip()
        if not raw:
            return None
        try:
            return parse_ist_target(raw, now_ist=synced_now_ist(offset_seconds))
        except ValueError as exc:
            print(f"  {exc}")


def ensure_playwright():
    try:
        from playwright.sync_api import sync_playwright

        return sync_playwright
    except ImportError:
        print("\n[ERROR] Playwright is not installed.")
        print("Run these commands first:")
        print("  pip install -r requirements.txt")
        print("  playwright install chromium")
        sys.exit(1)


def open_persistent_browser(playwright, url: str):
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    launch_kwargs = {
        "user_data_dir": str(PROFILE_DIR),
        "headless": False,
        "viewport": None,
        "args": ["--start-maximized"],
    }
    try:
        context = playwright.chromium.launch_persistent_context(
            channel="chrome", **launch_kwargs
        )
        print("Using installed Google Chrome.")
    except Exception as chrome_err:
        print(f"Google Chrome launch failed ({chrome_err.__class__.__name__}); trying bundled Chromium...")
        context = playwright.chromium.launch_persistent_context(**launch_kwargs)
    page = context.pages[0] if context.pages else context.new_page()
    print(f"Opening {url} ...")
    page.goto(url, wait_until="domcontentloaded")
    return context, page


def run_login_mode() -> None:
    url = prompt_url()
    sync_playwright = ensure_playwright()
    with sync_playwright() as p:
        context, _ = open_persistent_browser(p, url)
        print("\nBrowser is open with your persistent profile:")
        print(f"  {PROFILE_DIR}")
        print("Log into your District account manually in the browser window.")
        input("Press Enter here when you are done to save and close... ")
        context.close()
    print("Session saved.")


def wait_until(target_ts: float, offset_seconds: float, lead_seconds: float = 0.0) -> None:
    """Display a terminal countdown until (target_ts - lead_seconds)."""
    wake_ts = target_ts - lead_seconds
    last_printed = -1
    while True:
        now_ts = time.time() + offset_seconds
        remaining = wake_ts - now_ts
        if remaining <= 0:
            break
        whole = int(remaining)
        if whole != last_printed:
            last_printed = whole
            actual_rem = max(0.0, target_ts - now_ts)
            print(
                f"\rWaiting for drop time... T-{format_countdown(actual_rem)} "
                f"(now {format_ist_ms(synced_now_ist(offset_seconds))})",
                end="",
                flush=True,
            )
        time.sleep(min(0.2, max(0.005, remaining)))
    print()


def run_drop_mode(offset_seconds: float) -> None:
    url = prompt_url()
    target_dt = prompt_target_time(offset_seconds)
    selector = DEFAULT_SELECTOR
    timeout_sec = 60
    reload_if_missing = False

    now_dt = synced_now_ist(offset_seconds)
    delta = (target_dt - now_dt).total_seconds() if target_dt is not None else 0.0
    print()
    print(f"Event URL : {url}")
    if target_dt is None:
        print("Target    : immediately")
    else:
        print(f"Target    : {format_ist_ms(target_dt)} ({delta:+.2f}s from now)")
    print(f"Selector  : {selector}")
    print(f"Timeout   : {timeout_sec}s")
    print(f"Profile   : {PROFILE_DIR}")
    if target_dt is not None and delta < 0:
        print("Note: Target time has already passed — watching immediately.")
    print()

    sync_playwright = ensure_playwright()
    with sync_playwright() as p:
        context, page = open_persistent_browser(p, url)
        try:
            if target_dt is not None and delta > 0:
                wait_until(target_dt.timestamp(), offset_seconds, lead_seconds=0.0)

            print(
                f"[{format_ist_ms(synced_now_ist(offset_seconds))}] "
                f"Watching for enabled button ({selector}) via MutationObserver..."
            )
            config = {
                "selector": selector,
                "textFallbacks": ["book tickets", "book now", "join queue"]
                if selector == DEFAULT_SELECTOR
                else [],
                "timeoutMs": timeout_sec * 1000,
                "fallbackPollMs": 50,
            }

            if reload_if_missing and timeout_sec > 3:
                first_config = {**config, "timeoutMs": 3000}
                result = page.evaluate(OBSERVER_SCRIPT_TEMPLATE, first_config)
                if not result.get("found"):
                    print(
                        f"[{format_ist_ms(synced_now_ist(offset_seconds))}] "
                        "Button not ready after 3s — performing single page reload..."
                    )
                    page.reload(wait_until="domcontentloaded")
                    remaining_ms = max(1000, (timeout_sec - 3) * 1000)
                    result = page.evaluate(
                        OBSERVER_SCRIPT_TEMPLATE, {**config, "timeoutMs": remaining_ms}
                    )
            else:
                result = page.evaluate(OBSERVER_SCRIPT_TEMPLATE, config)

            now_str = format_ist_ms(synced_now_ist(offset_seconds))
            if result.get("found"):
                page.locator('[data-dda-target="1"]').first.click()
                now_str = format_ist_ms(synced_now_ist(offset_seconds))
                print(
                    f"[{now_str}] CLICKED! "
                    f"(method={result.get('source')}, matched={result.get('matchedBy')}, "
                    f"tag={result.get('tag')}, elapsed={result.get('elapsedMs')}ms)"
                )
                play_alert(success=True)
                print("Continue your queue / seat selection / payment in the browser window.")
            else:
                print(
                    f"[{now_str}] Timed out after {timeout_sec}s "
                    f"(selector not enabled). Debug: {json.dumps(result)}"
                )
                play_alert(success=False)

            input("\nPress Enter to close the browser when you are finished... ")
        finally:
            context.close()


def main() -> None:
    offset_seconds, sync_source = estimate_clock_offset_seconds()
    print_banner(offset_seconds, sync_source)
    print("Select mode:")
    print("  1. Open browser to log in / prep profile")
    print("  2. Timed drop launcher (watch & click at IST target time)")
    while True:
        choice = input("-> ").strip()
        if choice in ("1", "2"):
            break
        print("  Enter 1 or 2.")
    print()

    if choice == "1":
        run_login_mode()
    else:
        run_drop_mode(offset_seconds)


if __name__ == "__main__":
    main()
