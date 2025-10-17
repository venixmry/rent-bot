from sqlalchemy import select
from sqlalchemy.orm import Session
from models import Listing, SentLog
from datetime import datetime

def keep_new_listings(db: Session, items: list[dict]) -> list[Listing]:
    new = []
    for it in items:
        exists = db.execute(
            select(Listing).where(Listing.source==it["source"], Listing.external_id==it["external_id"])
        ).scalar_one_or_none()
        if exists:
            continue
        l = Listing(**it)
        db.add(l)
        new.append(l)
    db.commit()
    return new

def mark_sent(db: Session, user_id: int, listing):
    db.add(SentLog(user_id=user_id, listing_source=listing.source, listing_external_id=listing.external_id, sent_at=datetime.utcnow()))
    db.commit()
