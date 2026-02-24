#!/usr/bin/env python3
"""
Snälltåget biljettbevakare: söker utresa Stockholm–Berlin 28 maj 16:25 och hemresa
Berlin–Stockholm 31 maj 21:06; skickar Telegram om bäddplats eller egen kupé finns.
"""
import os
import re
import sys
from dotenv import load_dotenv
import requests
from playwright.sync_api import sync_playwright

load_dotenv()

BASE_URL = "https://www.snalltaget.se"


def send_telegram(message: str) -> bool:
    token = os.environ.get("TELEGRAM_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("TELEGRAM_TOKEN eller TELEGRAM_CHAT_ID saknas. Sätt dem i .env eller miljön.")
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    params = {"chat_id": chat_id, "text": message}
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        return True
    except Exception as e:
        print(f"Telegram-fel: {e}")
        return False


def main() -> int:
    if not os.environ.get("TELEGRAM_TOKEN") or not os.environ.get("TELEGRAM_CHAT_ID"):
        print("Kräver TELEGRAM_TOKEN och TELEGRAM_CHAT_ID (t.ex. i .env).")
        return 1

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.goto(BASE_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_load_state("networkidle", timeout=15000)

            # Från: combobox Varifrån vill du resa? → Stockho → Stockholm C
            page.get_by_role("combobox", name="Varifrån vill du resa?").click()
            page.get_by_role("combobox", name="Varifrån vill du resa?").fill("Stockho")
            page.get_by_role("option", name="Stockholm C").click()

            # Till: combobox Vart vill du resa? → berlin → Berlin Hbf
            page.get_by_role("combobox", name="Vart vill du resa?").click()
            page.get_by_role("combobox", name="Vart vill du resa?").fill("berlin")
            page.get_by_role("option", name="Berlin Hbf").click()

            page.get_by_role("button", name="Sök resa").click()
            page.wait_for_timeout(2000)

            page.get_by_role("button", name="Enkel resa").click()
            page.wait_for_timeout(500)

            # Datum: klicka #d-next tills maj 2026 visas i d-calendar, välj 28
            max_clicks = 5
            for _ in range(max_clicks):
                calendar_text = page.locator(".d-calendar").inner_text().lower()
                if "maj" in calendar_text and "26" in calendar_text:
                    break
                page.locator("#d-next").click()
                page.wait_for_timeout(200)
            page.locator("label").filter(has_text="29").nth(1).click()

            page.get_by_role("button", name="Sök resa").click()
            page.wait_for_timeout(3000)

            # Välj tåget 16:25 » 07:29 | 15:041
            page.get_by_text("16:25 » 07:29 | 15:041").click()
            page.get_by_role("button", name="Fortsätt").click()

            # Vänta på prisalternativ-sidan
            page.wait_for_timeout(3000)

            # Sök efter "Egen kupé" eller "bäddplats" i sidinnehållet
            body_text = page.locator("body").inner_text()
            body_lower = body_text.lower()
            # "Egen kupé" räknas, men inte "Egen kupé sittplats"
            has_egen_kupé = bool(re.search(r"egen kupé(?!\s*sittplats)", body_lower))
            has_liggplats = "bäddplats" in body_lower or has_egen_kupé

            if has_liggplats:
                msg = (
                    "Snälltåget Stockholm–Berlin: Bäddplats eller egen kupé tillgänglig "
                    "för 28 maj 2026, avgång 16:25. Boka på snalltaget.se"
                )
                if send_telegram(msg):
                    print("Telegram skickat: bäddplats eller egen kupé hittad.")
                else:
                    return 1
            else:
                print("Utresa: ingen bäddplats eller egen kupé tillgänglig just nu.")

            # Hemresa: helt ny sökning Berlin → Stockholm C, 31 maj 2026, avgång 21:06
            page.goto(BASE_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_load_state("networkidle", timeout=15000)

            page.get_by_role("combobox", name="Varifrån vill du resa?").click()
            page.get_by_role("combobox", name="Varifrån vill du resa?").fill("berlin")
            page.get_by_role("option", name="Berlin Hbf").click()

            page.get_by_role("combobox", name="Vart vill du resa?").click()
            page.get_by_role("combobox", name="Vart vill du resa?").fill("Stockho")
            page.get_by_role("option", name="Stockholm C").click()

            page.get_by_role("button", name="Sök resa").click()
            page.wait_for_timeout(2000)

            page.get_by_role("button", name="Enkel resa").click()
            page.wait_for_timeout(500)

            max_clicks = 36
            for _ in range(max_clicks):
                calendar_text = page.locator(".d-calendar").inner_text().lower()
                if "maj" in calendar_text and "26" in calendar_text:
                    break
                page.locator("#d-next").click()
                page.wait_for_timeout(200)
            page.locator("label").filter(has_text="31").first.click()

            page.get_by_role("button", name="Sök resa").click()
            page.wait_for_timeout(3000)

            page.get_by_text("21:06", exact=False).first.click()
            page.get_by_role("button", name="Fortsätt").click()

            page.wait_for_timeout(3000)

            body_text = page.locator("body").inner_text()
            body_lower = body_text.lower()
            has_egen_kupé = bool(re.search(r"egen kupé(?!\s*sittplats)", body_lower))
            has_liggplats_return = "bäddplats" in body_lower or has_egen_kupé

            if has_liggplats_return:
                msg = (
                    "Snälltåget hemresa Berlin–Stockholm: Bäddplats eller egen kupé tillgänglig "
                    "för 31 maj 2026, avgång 21:06. Boka på snalltaget.se"
                )
                if send_telegram(msg):
                    print("Telegram skickat: bäddplats eller egen kupé hittad på hemresa.")
                else:
                    return 1
            else:
                print("Hemresa: ingen bäddplats eller egen kupé tillgänglig just nu.")

        finally:
            browser.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
