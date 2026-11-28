from collections import Counter
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models.music import Category, Song, Favorite
from app.models.user import MoodEntry, RecommendationFeedback
from app.services.mood_recommender import predict_mood_and_recommend, MOOD_DIRECTIONS
from app.services.stream_service import fetch_online_streams

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@login_required
def home():
    categories = Category.query.all()
    online_tracks = fetch_online_streams("afrobeat amapiano kenyan hits", limit=12)
    user_fav_ids = {fav.song_id for fav in current_user.favorites.all()}
    return render_template(
        'home.html',
        title='Discover',
        categories=categories,
        online_tracks=online_tracks,
        songs=[],
        user_fav_ids=user_fav_ids,
        active_category=None,
        search_query='',
        is_favorites_page=False
    )

@main_bp.route('/category/<int:category_id>')
@login_required
def category_filter(category_id):
    categories = Category.query.all()
    selected_category = Category.query.get_or_404(category_id)
    online_tracks = fetch_online_streams(f"{selected_category.name} music", limit=12)
    user_fav_ids = {fav.song_id for fav in current_user.favorites.all()}
    return render_template(
        'home.html',
        title=selected_category.name,
        categories=categories,
        online_tracks=online_tracks,
        songs=[],
        user_fav_ids=user_fav_ids,
        active_category=selected_category,
        search_query='',
        is_favorites_page=False
    )

@main_bp.route('/search')
@login_required
def search():
    query = request.args.get('q', '').strip()
    categories = Category.query.all()
    user_fav_ids = {fav.song_id for fav in current_user.favorites.all()}

    if query:
        online_tracks = fetch_online_streams(query, limit=16)
    else:
        online_tracks = fetch_online_streams("afrobeat amapiano hits", limit=12)

    return render_template(
        'home.html',
        title=f'Search: {query}' if query else 'Discover',
        categories=categories,
        online_tracks=online_tracks,
        songs=[],
        user_fav_ids=user_fav_ids,
        active_category=None,
        search_query=query,
        is_favorites_page=False
    )

@main_bp.route('/favorites')
@login_required
def favorites():
    categories = Category.query.all()
    user_favs = current_user.favorites.all()
    songs = [fav.song for fav in user_favs if fav.song]
    user_fav_ids = {song.id for song in songs}
    return render_template(
        'home.html',
        title='Your Library',
        categories=categories,
        online_tracks=[],
        songs=songs,
        user_fav_ids=user_fav_ids,
        active_category=None,
        search_query='',
        is_favorites_page=True
    )

@main_bp.route('/favorite/<int:song_id>', methods=['POST'])
@login_required
def toggle_favorite(song_id):
    song = Song.query.get_or_404(song_id)
    existing_fav = Favorite.query.filter_by(user_id=current_user.id, song_id=song.id).first()

    if existing_fav:
        db.session.delete(existing_fav)
        db.session.commit()
        flash(f'Removed "{song.title}" from your favourites.', 'info')
    else:
        new_fav = Favorite(user_id=current_user.id, song_id=song.id)
        db.session.add(new_fav)
        db.session.commit()
        flash(f'Added "{song.title}" to your favourites!', 'success')

    return redirect(request.referrer or url_for('main.home'))

@main_bp.route('/mood-companion', methods=['GET', 'POST'])
@login_required
def mood_companion():
    user_fav_ids = {fav.song_id for fav in current_user.favorites.all()}
    result = None
    mood_input = ""

    if request.method == 'POST':
        mood_input = request.form.get('mood_text', '').strip()
        if mood_input:
            result = predict_mood_and_recommend(mood_input, user=current_user)
            if result is None:
                flash('ML model not trained yet. Run python ml/train_mood_model.py first.', 'warning')
        else:
            flash('Tell MoodSync AI how you are feeling first!', 'info')

    recent_entries = current_user.mood_entries.order_by(MoodEntry.timestamp.desc()).limit(10).all()
    all_entries = current_user.mood_entries.all()
    mood_counts = Counter(entry.predicted_mood for entry in all_entries)
    user_feedback_map = {
        fb.song_id: fb.is_helpful for fb in current_user.feedbacks.all()
    }

    return render_template(
        'mood_companion.html',
        title='AI Mood Companion',
        result=result,
        mood_input=mood_input,
        user_fav_ids=user_fav_ids,
        recent_entries=recent_entries,
        mood_counts=dict(mood_counts),
        user_feedback_map=user_feedback_map,
        available_moods=list(MOOD_DIRECTIONS.keys())
    )

@main_bp.route('/recommendation-feedback/<int:song_id>', methods=['POST'])
@login_required
def submit_feedback(song_id):
    song = Song.query.get_or_404(song_id)
    is_helpful = request.form.get('is_helpful') == '1'
    entry_id = request.form.get('entry_id', type=int)

    existing = RecommendationFeedback.query.filter_by(
        user_id=current_user.id,
        song_id=song.id
    ).first()

    if existing:
        existing.is_helpful = is_helpful
        existing.mood_entry_id = entry_id
    else:
        fb = RecommendationFeedback(
            user_id=current_user.id,
            song_id=song.id,
            mood_entry_id=entry_id,
            is_helpful=is_helpful
        )
        db.session.add(fb)

    db.session.commit()
    flash(f'Feedback saved for "{song.title}". Future rankings will adapt to your taste!', 'success')
    return redirect(url_for('main.mood_companion'))