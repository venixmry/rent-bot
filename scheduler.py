import os, asyncio
from dotenv import load_dotenv
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from db import SessionLocal
from models import UserPrefs
from filters import SearchFilters
from scrapers.yad2 import Yad2Scraper
from utils import keep_new_listings, mark_sent

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
INTERVAL = int(os.getenv("RUN_INTERVAL_MINUTES", "10"))

bot = Bot(token=BOT_TOKEN)

async def run_once():
    db = SessionLocal()
    users = db.query(UserPrefs).all()
    for u in users:
        f = SearchFilters(
            city=u.city, address_contains=u.address_contains,
            price_min=u.price_min, price_max=u.price_max,
            rooms_min=u.rooms_min, rooms_max=u.rooms_max,
            brokerage=u.brokerage or "any"
        )
        scraper = Yad2Scraper()
        items = await scraper.search(f)
        new = keep_new_listings(db, items)
        for l in new[:10]:
            text = (f"🏷️ {l.title or 'מודעה'}\n"
                    f"📍 {l.city or ''} {l.address or ''}\n"
                    f"💰 {l.price or 'לא צוין'} ₪ | 🛏 {l.rooms or '?'} חדרים\n"
                    f"🔗 {l.url}")
            try:
                await bot.send_message(u.user_id, text)
                mark_sent(db, u.user_id, l)
            except Exception:
                pass
    db.close()

async def main():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(run_once, "interval", minutes=INTERVAL)
    scheduler.start()
    while True:
        await asyncio.sleep(3600)

if __name__ == "__main__":
    asyncio.run(main())
