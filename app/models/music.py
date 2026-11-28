from app import db

class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.String(256))
    songs = db.relationship('Song', backref='category', lazy='dynamic')


class Song(db.Model):
    __tablename__ = 'songs'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    artist = db.Column(db.String(120), nullable=False)
    genre = db.Column(db.String(64), nullable=False)
    song_type = db.Column(db.String(32), default='track')
    duration = db.Column(db.String(16))
    cover_art = db.Column(db.String(256))
    audio_file = db.Column(db.String(256), nullable=True)  # e.g., 'audio/chill_vibes.mp3'
    external_url = db.Column(db.String(256), nullable=True)
    provider = db.Column(db.String(64), default='MoodSync Stream')
    mood_tags = db.Column(db.String(256))
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)


class Favorite(db.Model):
    __tablename__ = 'favorites'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    song_id = db.Column(db.Integer, db.ForeignKey('songs.id'), nullable=False)
    song = db.relationship('Song')