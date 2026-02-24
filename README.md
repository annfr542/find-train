# Snälltåget biljettbevakare

Automatiserad bevakning av Snälltåget Stockholm–Berlin (28 maj 2026, avgång 16:25 med byte). Körs via GitHub Actions var 20:e minut och skickar Telegram-notis om **bäddplats** blir tillgänglig.

## Krav

- Python 3.11+
- Telegram-bot (token + chat ID)

---

## 1. Telegram-bot

1. Öppna [@BotFather](https://t.me/BotFather) i Telegram.
2. Skicka `/newbot` och följ instruktionerna (namn och användarnamn för boten).
3. Spara den **token** BotFather ger dig (t.ex. `123456789:ABCdefGHI...`). Den används som `TELEGRAM_TOKEN`.

---

## 2. Hitta ditt Chat ID

1. Skicka ett meddelande till din nya bot (t.ex. "Hej").
2. Öppna i webbläsaren (ersätt `<TOKEN>` med din token):
   ```
   https://api.telegram.org/bot<TOKEN>/getUpdates
   ```
3. I JSON-svaret, leta upp `"chat":{"id": 123456789}` – det numret är ditt **Chat ID**.
4. Alternativt: använd [@userinfobot](https://t.me/userinfobot) och skicka den ett meddelande; den visar ditt ID.

---

## 3. GitHub Secrets (för Actions)

1. Gå till ditt repo på GitHub → **Settings** → **Secrets and variables** → **Actions**.
2. Klicka **New repository secret**.
3. Skapa:
   - `TELEGRAM_TOKEN` – token från BotFather.
   - `TELEGRAM_CHAT_ID` – ditt Chat ID (siffror, t.ex. `987654321`).

Workflow-filen skickar redan dessa till scriptet som miljövariabler.

---

## 4. Köra lokalt och testa

### Sätt token och Chat ID lokalt

Välj ett av sätten:

**Rekommenderat – filen `.env`**

1. Skapa en fil `.env` i projektroten (samma mapp som `check_train.py`).
2. Lägg in (ersätt med dina värden):

   ```
   TELEGRAM_TOKEN=123456:ABC-DEF...
   TELEGRAM_CHAT_ID=987654321
   ```

3. Scriptet laddar automatiskt `.env` via `python-dotenv`. Committa aldrig `.env` (den finns i `.gitignore`).

**Alternativt – miljövariabler i terminalen**

```bash
export TELEGRAM_TOKEN=123456:ABC-DEF...
export TELEGRAM_CHAT_ID=987654321
python3 check_train.py
```

### Installation och körning

På macOS (och många Linux) heter kommandona ofta `python3` och `pip3`. Använd dem om `python`/`pip` ger "command not found":

```bash
pip3 install -r requirements.txt
python3 -m playwright install chromium
python3 check_train.py
```

**Alternativ: virtuell miljö (venv)** – då fungerar `pip` och `python` inuti miljön:

```bash
python3 -m venv .venv
source .venv/bin/activate   # På Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
python check_train.py
```

Du kan kopiera `.env.example` till `.env` och fylla i värdena:

```bash
cp .env.example .env
# Redigera .env och lägg in TELEGRAM_TOKEN och TELEGRAM_CHAT_ID
```

---

## 5. Selectors och felsökning

Snälltågets webbplats är dynamisk och kan byta HTML-struktur. Om scriptet inte hittar knappar eller fält:

1. Gå till [snalltaget.se](https://www.snalltaget.se) och gör en sökning manuellt tills du når rätt steg.
2. Högerklicka på det element som ska klickas eller fyllas i (t.ex. "Sök resa", "bäddplats", "Fortsätt") → **Inspektera**.
3. Notera klassnamn, `data-testid` eller annan selector och uppdatera motsvarande rad i `check_train.py`.

Scriptet använder bland annat:

- Textbaserade selektorer (t.ex. "Sök resa", "Fortsätt", "bäddplats") där det går.
- `wait_for_selector` med 30 s timeout så att JS hinner ladda.

---

## Övrigt

- **Vilket tåg?** Scriptet söker avgång **16:25 med ett byte** (inte direktresan) för **28 maj 2026**, enkel resa Stockholm B → Berlin Hbf.
- **Vad triggar notis?** Om ordet **"bäddplats"** finns bland prisalternativen på nästa sida skickas ett Telegram-meddelande.
