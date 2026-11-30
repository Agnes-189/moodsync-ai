from app import db
from app.models.music import Category

def seed_database():
    # Only seed if categories don't exist yet
    if Category.query.first():
        return

    # Full Phase 2 Taxonomy
    categories_data = [
        {"name": "Afrobeat", "description": "Afrobeats hits, Nigerian Afrobeats, Afro-fusion, African hits."},
        {"name": "Kenyan Music", "description": "Kenyan R&B, Gengetone, Kenyan hip-hop, Kenyan hits."},
        {"name": "Amapiano", "description": "Soulful Amapiano, private school piano, log-drum sounds."},
        {"name": "R&B", "description": "Kenyan R&B, African R&B, international R&B, slow jams."},
        {"name": "Hip-Hop", "description": "Kenyan rap, African hip-hop, international hip-hop."},
        {"name": "Gospel", "description": "Kenyan gospel, African gospel, worship."},
        {"name": "Dancehall", "description": "Jamaican dancehall, African dancehall."},
        {"name": "DJ Mixes", "description": "Afrobeat mixes, Amapiano mixes, Kenyan mixes, party mixes."},
        {"name": "Love & Romance", "description": "Love songs, heartbreak, romantic playlists."},
        {"name": "Chill & Relax", "description": "Acoustic, lo-fi, instrumentals, ambient."}
    ]

    for cat in categories_data:
        new_cat = Category(name=cat["name"], description=cat["description"])
        db.session.add(new_cat)
    
    db.session.commit()
    print("Database seeded with full Phase 2 taxonomy.")