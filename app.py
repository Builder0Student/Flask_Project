from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///arabcast.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    likes = db.relationship('Like', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    library_items = db.relationship('LibraryItem', backref='user', lazy='dynamic', cascade='all, delete-orphan')


class Content(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    content_type = db.Column(db.String(50), nullable=False)  # 'broadcast', 'quran', 'arabic_content'
    audio_url = db.Column(db.String(500))
    thumbnail_url = db.Column(db.String(500))
    duration = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    likes = db.relationship('Like', backref='content', lazy='dynamic', cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='content', lazy='dynamic', cascade='all, delete-orphan')
    library_items = db.relationship('LibraryItem', backref='content', lazy='dynamic', cascade='all, delete-orphan')


class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=False)
    comment_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class LibraryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Routes
@app.route('/')
def index():
    broadcasts = Content.query.filter_by(content_type='broadcast').limit(8).all()
    quran = Content.query.filter_by(content_type='quran').limit(8).all()
    arabic_content = Content.query.filter_by(content_type='arabic_content').limit(8).all()

    # Get recommendations if user is logged in
    recommendations = []
    if current_user.is_authenticated:
        # Simple recommendation: get content similar to what user has liked
        liked_content_ids = [like.content_id for like in current_user.likes.all()]
        if liked_content_ids:
            recommendations = Content.query.filter(
                Content.id.notin_(liked_content_ids)
            ).limit(6).all()

    return render_template('index.html',
                           broadcasts=broadcasts,
                           quran=quran,
                           arabic_content=arabic_content,
                           recommendations=recommendations)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        # Check if user exists
        user = User.query.filter_by(username=username).first()
        if user:
            flash('Username already exists', 'error')
            return redirect(url_for('register'))

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already registered', 'error')
            return redirect(url_for('register'))

        # Create new user
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        user = User.query.filter_by(username=username).first()

        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid username or password', 'error')
            return redirect(url_for('login'))

        login_user(user, remember=remember)
        next_page = request.args.get('next')
        return redirect(next_page) if next_page else redirect(url_for('index'))

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


@app.route('/library')
@login_required
def library():
    library_items = current_user.library_items.all()
    content_items = [item.content for item in library_items]
    return render_template('library.html', content_items=content_items)


@app.route('/search')
def search():
    query = request.args.get('q', '')
    if query:
        results = Content.query.filter(
            db.or_(
                Content.title.contains(query),
                Content.description.contains(query)
            )
        ).all()
    else:
        results = []

    return render_template('search.html', query=query, results=results)


@app.route('/content/<int:content_id>')
def content_detail(content_id):
    content = Content.query.get_or_404(content_id)
    comments = Comment.query.filter_by(content_id=content_id).order_by(Comment.created_at.desc()).all()

    is_liked = False
    is_in_library = False

    if current_user.is_authenticated:
        is_liked = Like.query.filter_by(user_id=current_user.id, content_id=content_id).first() is not None
        is_in_library = LibraryItem.query.filter_by(user_id=current_user.id, content_id=content_id).first() is not None

    return render_template('content_detail.html',
                           content=content,
                           comments=comments,
                           is_liked=is_liked,
                           is_in_library=is_in_library)


# API Routes for AJAX functionality
@app.route('/api/like/<int:content_id>', methods=['POST'])
@login_required
def toggle_like(content_id):
    content = Content.query.get_or_404(content_id)
    existing_like = Like.query.filter_by(user_id=current_user.id, content_id=content_id).first()

    if existing_like:
        db.session.delete(existing_like)
        liked = False
    else:
        new_like = Like(user_id=current_user.id, content_id=content_id)
        db.session.add(new_like)
        liked = True

    db.session.commit()
    like_count = Like.query.filter_by(content_id=content_id).count()

    return jsonify({'liked': liked, 'like_count': like_count})


@app.route('/api/library/<int:content_id>', methods=['POST'])
@login_required
def toggle_library(content_id):
    content = Content.query.get_or_404(content_id)
    existing_item = LibraryItem.query.filter_by(user_id=current_user.id, content_id=content_id).first()

    if existing_item:
        db.session.delete(existing_item)
        added = False
    else:
        new_item = LibraryItem(user_id=current_user.id, content_id=content_id)
        db.session.add(new_item)
        added = True

    db.session.commit()

    return jsonify({'added': added})


@app.route('/api/comment/<int:content_id>', methods=['POST'])
@login_required
def add_comment(content_id):
    content = Content.query.get_or_404(content_id)
    comment_text = request.json.get('comment')

    if comment_text:
        new_comment = Comment(
            user_id=current_user.id,
            content_id=content_id,
            comment_text=comment_text
        )
        db.session.add(new_comment)
        db.session.commit()

        return jsonify({
            'success': True,
            'comment': {
                'username': current_user.username,
                'text': comment_text,
                'created_at': new_comment.created_at.strftime('%Y-%m-%d %H:%M')
            }
        })

    return jsonify({'success': False}), 400


@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)


# Initialize database and add sample data
def init_db():
    with app.app_context():
        db.create_all()

        # Add sample content if database is empty
        if Content.query.count() == 0:
            sample_content = [
                # Broadcasts
                Content(title="Morning Islamic Talk", description="Daily morning broadcast with Islamic teachings",
                        content_type="broadcast", duration="45:00"),
                Content(title="Evening Reflections", description="Evening program for spiritual reflection",
                        content_type="broadcast", duration="30:00"),
                Content(title="Friday Sermon", description="Weekly Friday sermon broadcast",
                        content_type="broadcast", duration="60:00"),
                Content(title="Youth Islamic Program", description="Islamic teachings for young Muslims",
                        content_type="broadcast", duration="25:00"),

                # Quran
                Content(title="Surah Al-Fatiha", description="The Opening - First chapter of the Holy Quran",
                        content_type="quran", duration="2:00"),
                Content(title="Surah Al-Baqarah", description="The Cow - Second chapter of the Holy Quran",
                        content_type="quran", duration="120:00"),
                Content(title="Surah Yasin", description="The Heart of the Quran",
                        content_type="quran", duration="15:00"),
                Content(title="Surah Al-Mulk", description="The Sovereignty - 67th chapter",
                        content_type="quran", duration="8:00"),

                # Arabic Content
                Content(title="Arabic Poetry Collection", description="Classical Arabic poetry readings",
                        content_type="arabic_content", duration="20:00"),
                Content(title="Learn Arabic - Beginner", description="Basic Arabic language lessons",
                        content_type="arabic_content", duration="30:00"),
                Content(title="Arabic Stories", description="Traditional Arabic folk stories",
                        content_type="arabic_content", duration="25:00"),
                Content(title="Arabic Calligraphy Tutorial", description="Learn the art of Arabic calligraphy",
                        content_type="arabic_content", duration="40:00"),
            ]

            for content in sample_content:
                db.session.add(content)

            db.session.commit()
            print("Sample data added successfully!")


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
