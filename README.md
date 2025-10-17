# Rent Bot (Telegram) – Yad2-style search helper

## Quick start (local)
```bash
pip install -r requirements.txt
python -m playwright install
cp .env.example .env  # edit BOT_TOKEN
python scripts/init_db.py
python bot.py
```

## Railway deploy (recommended)
1. Push this folder to GitHub (except `.env`).
2. Create a project on Railway and deploy this repo (Dockerfile included).
3. Environment Variables:
   - `BOT_TOKEN` = your token from BotFather
   - `RUN_INTERVAL_MINUTES` = 10
   - `DB_URL` = `sqlite:////data/bot.db`
4. Add a **Volume** and mount it to `/data` for persistent DB.
5. Create two services from the same repo:
   - Service #1 (bot): start command from Dockerfile (`python bot.py`).
   - Service #2 (scheduler): override start command to `python scheduler.py`.
6. Logs → validate bot started; open your bot in Telegram and send `/start`.

## Notes
- Respect each website's Terms of Use. Keep scraping light and send links only.
- If DOM changes, update the selectors in `scrapers/yad2.py`.
