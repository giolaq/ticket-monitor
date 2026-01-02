#!/usr/bin/env python3
"""Monitor ticket availability and notify via Telegram."""

import requests
import time
import os
import sys
import argparse
from datetime import datetime

# Fun spinner frames
DANCER_FRAMES = [
    "  \\o/  ",
    "   |   ",
    "  / \\  ",
    "",
    "  \\o\\  ",
    "   |   ",
    "  / \\  ",
    "",
    "  /o/  ",
    "   |   ",
    "  / \\  ",
    "",
    "  \\o/  ",
    "   |   ",
    "  / \\  ",
]

SALSA_FRAMES = [
    ("   o    o   ", "  /|\\  /|\\  ", "  / \\  / \\  "),
    ("   o    o   ", "  /|\\  \\|/  ", "  / \\  / \\  "),
    ("   o    o   ", "  \\|/  /|\\  ", "  / \\  / \\  "),
    ("   o    o   ", "  \\|/  \\|/  ", "  / \\  / \\  "),
]


class Spinner:
    """Animated spinner to show the script is running."""

    def __init__(self):
        self.running = False
        self.thread = None

    def spin(self, duration):
        """Show animation for the given duration in seconds."""
        self.running = True
        start = time.time()
        frame_idx = 0

        while self.running and (time.time() - start) < duration:
            elapsed = int(time.time() - start)
            remaining = duration - elapsed
            mins, secs = divmod(remaining, 60)

            # Get current frame
            frame = SALSA_FRAMES[frame_idx % len(SALSA_FRAMES)]

            # Build display
            sys.stdout.write("\033[2K\r")  # Clear line
            print(f"\r{frame[0]}", end="")
            sys.stdout.write(f"\033[E\033[2K{frame[1]}   Next check in {mins:02d}:{secs:02d}")
            sys.stdout.write(f"\033[E\033[2K{frame[2]}")
            sys.stdout.write("\033[2A")  # Move cursor up
            sys.stdout.flush()

            time.sleep(0.3)
            frame_idx += 1

        # Clear the animation
        sys.stdout.write("\033[2K\r")
        sys.stdout.write("\033[E\033[2K")
        sys.stdout.write("\033[E\033[2K")
        sys.stdout.write("\033[2A")
        sys.stdout.flush()

    def stop(self):
        self.running = False

# Configuration
URL = "https://www.salsateca.co.uk/event-details/nye-by-the-river-welcome-2026"
CHECK_INTERVAL = 300  # 5 minutes

# Telegram settings - set via environment variables
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "YOUR_CHAT_ID")


def send_telegram(message):
    """Send a message via Telegram."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        if not response.ok:
            print(f"Telegram API error: {response.text}")
        return response.ok
    except Exception as e:
        print(f"Telegram error: {e}")
        return False


def check_availability():
    """Check the page for sold out status."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }
        response = requests.get(URL, headers=headers, timeout=30)
        html = response.text.lower()

        sold_out_count = html.count("sold out")

        return {
            "sold_out_count": sold_out_count,
            "success": True,
            "status_code": response.status_code,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def run_test():
    """Run a test to verify everything is working."""
    print("")
    print("  ╔═══════════════════════════════════════════╗")
    print("  ║     SALSATECA TICKET MONITOR - TEST MODE  ║")
    print("  ╚═══════════════════════════════════════════╝")
    print("")

    all_passed = True

    # Test 1: Check webpage
    print("TEST 1: Fetching event page...")
    print(f"  URL: {URL}")
    result = check_availability()

    if result["success"]:
        print(f"  Status: OK (HTTP {result['status_code']})")
        print(f"  'Sold Out' count: {result['sold_out_count']}")
        if result['sold_out_count'] > 0:
            print(f"  Result: Found {result['sold_out_count']} sold out ticket types")
        else:
            print("  Result: No 'Sold Out' text found - tickets may be available!")
    else:
        print(f"  Status: FAILED")
        print(f"  Error: {result['error']}")
        all_passed = False

    print("")

    # Test 2: Check Telegram credentials
    print("TEST 2: Checking Telegram configuration...")
    if "YOUR_" in TELEGRAM_BOT_TOKEN or "YOUR_" in TELEGRAM_CHAT_ID:
        print("  Status: FAILED")
        print("  Error: Telegram credentials not configured")
        print("  Fix: Edit monitor.py and set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
        all_passed = False
    else:
        print(f"  Bot Token: {TELEGRAM_BOT_TOKEN[:10]}...{TELEGRAM_BOT_TOKEN[-5:]}")
        print(f"  Chat ID: {TELEGRAM_CHAT_ID}")
        print("  Status: OK (credentials configured)")

    print("")

    # Test 3: Send test message
    print("TEST 3: Sending test message to Telegram...")
    if "YOUR_" not in TELEGRAM_BOT_TOKEN:
        test_msg = "Test message from Ticket Monitor!\n\nIf you see this, notifications are working."
        if send_telegram(test_msg):
            print("  Status: OK")
            print("  Check your Telegram - you should have received a message!")
        else:
            print("  Status: FAILED")
            print("  Could not send message. Check your bot token and chat ID.")
            all_passed = False
    else:
        print("  Status: SKIPPED (no credentials)")

    print("")
    print("-" * 50)

    if all_passed:
        print("All tests PASSED! You can now run: python3 monitor.py")
    else:
        print("Some tests FAILED. Please fix the issues above.")

    print("")
    return all_passed


def main():
    print("")
    print("  ╔═══════════════════════════════════════════╗")
    print("  ║     SALSATECA TICKET MONITOR              ║")
    print("  ║                                           ║")
    print("  ║         \\o/    \\o/                        ║")
    print("  ║          |      |    Let's dance!         ║")
    print("  ║         / \\    / \\                        ║")
    print("  ╚═══════════════════════════════════════════╝")
    print("")
    print(f"  Event: NYE BY THE RIVER - Welcome 2026")
    print(f"  Check interval: {CHECK_INTERVAL // 60} minutes")
    print("-" * 50)

    # Validate configuration
    if "YOUR_" in TELEGRAM_BOT_TOKEN or "YOUR_" in TELEGRAM_CHAT_ID:
        print("ERROR: Please set your Telegram credentials!")
        print("Edit this file or set environment variables:")
        print("  export TELEGRAM_BOT_TOKEN='your_token'")
        print("  export TELEGRAM_CHAT_ID='your_chat_id'")
        return

    # Send startup notification
    if send_telegram(
        "Ticket Monitor Started\n\n"
        "Monitoring NYE BY THE RIVER event for availability changes."
    ):
        print("Startup notification sent to Telegram")
    else:
        print("WARNING: Could not send Telegram notification")

    baseline = None
    spinner = Spinner()
    check_count = 0

    while True:
        check_count += 1
        result = check_availability()
        timestamp = datetime.now().strftime("%H:%M:%S")

        if not result["success"]:
            print(f"[{timestamp}] Error: {result['error']}")
        else:
            count = result["sold_out_count"]
            status = "SOLD OUT" if count > 0 else "AVAILABLE?"

            print(f"[{timestamp}] Check #{check_count}: {count} tickets sold out ({status})")

            if baseline is None:
                baseline = count
            elif count < baseline:
                # Fewer "Sold Out" messages = something may be available
                print("\n" + "!" * 50)
                print("  TICKETS MAY BE AVAILABLE!")
                print("!" * 50 + "\n")
                message = (
                    "TICKETS MAY BE AVAILABLE!\n\n"
                    f"'Sold Out' count changed from {baseline} to {count}\n\n"
                    f"Check now: {URL}"
                )
                if send_telegram(message):
                    print(f"[{timestamp}] Alert sent to Telegram!")
                baseline = count
            elif count > baseline:
                baseline = count

        # Show dancing animation while waiting
        print("")  # Empty lines for the animation
        print("")
        print("")
        spinner.spin(CHECK_INTERVAL)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monitor Salsateca tickets for availability")
    parser.add_argument(
        "--test", "-t",
        action="store_true",
        help="Run in test mode to verify configuration"
    )
    args = parser.parse_args()

    if args.test:
        sys.exit(0 if run_test() else 1)
    else:
        main()
