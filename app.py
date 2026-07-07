from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, current_user, login_user, logout_user, login_required
import os
import uuid
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from datetime import datetime

from plant_service import identify_plant, get_plant_choices

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///greenhouse.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'local_uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'error'


class AppUser(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Plant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    image_filename = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    soil_type = db.Column(db.String(200))
    sunlight_hours = db.Column(db.String(100))
    water_frequency = db.Column(db.String(200))
    fertilizer_type = db.Column(db.String(200))
    temperature = db.Column(db.String(50))
    humidity = db.Column(db.String(50))
    growth_milestone = db.Column(db.String(200))
    care_tips = db.Column(db.Text)
    detection_method = db.Column(db.String(50))
    user_id = db.Column(db.Integer, db.ForeignKey('app_user.id'), nullable=False)
    image_url = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('AppUser', backref=db.backref('plants', lazy=True))


class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200))
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(AppUser, int(user_id))


ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file, user_id):
    """Save uploaded image locally and return public URL path."""
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    ext = secure_filename(file.filename).rsplit('.', 1)[-1].lower()
    unique_name = f"{user_id}_{uuid.uuid4().hex[:12]}.{ext}"
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
    file.save(save_path)
    return unique_name, url_for('serve_upload', filename=unique_name)


def plant_info_to_record(plant_info, detection_method):
    tips = plant_info.get('care_tips', [])
    return {
        'name': plant_info['name'],
        'soil_type': plant_info['soil_type'],
        'sunlight_hours': plant_info['sunlight_hours'],
        'water_frequency': plant_info['water_frequency'],
        'fertilizer_type': plant_info['fertilizer_type'],
        'temperature': plant_info['temperature'],
        'humidity': plant_info['humidity'],
        'growth_milestone': plant_info['growth_milestone'],
        'care_tips': '\n'.join(tips) if isinstance(tips, list) else (tips or ''),
        'detection_method': detection_method,
    }


@app.context_processor
def inject_globals():
    return {
        'current_user': current_user,
        'plant_choices': get_plant_choices(),
    }


with app.app_context():
    db.create_all()


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('upload'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = AppUser.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash('Welcome back! You are now logged in.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('upload'))

        flash('Invalid email or password. Please try again.', 'error')

    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('upload'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('signup.html')

        if AppUser.query.filter_by(email=email).first():
            flash('An account with this email already exists.', 'error')
            return render_template('signup.html')

        user = AppUser(email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('signup.html')


@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'photo' not in request.files:
            flash('No file selected.', 'error')
            return redirect(request.url)

        file = request.files['photo']
        if file.filename == '':
            flash('No file selected.', 'error')
            return redirect(request.url)

        if not allowed_file(file.filename):
            flash('Invalid file type. Please upload JPG, PNG, GIF, or WEBP.', 'error')
            return redirect(request.url)

        try:
            selected_type = request.form.get('plant_type') or None
            if selected_type == 'auto':
                selected_type = None

            plant_info, detection_method = identify_plant(file, file.filename, selected_type)
            stored_name, file_url = save_upload(file, current_user.id)

            record_data = plant_info_to_record(plant_info, detection_method)
            new_plant = Plant(
                image_filename=stored_name,
                image_url=file_url,
                user_id=current_user.id,
                **record_data,
            )
            db.session.add(new_plant)
            db.session.commit()

            flash(f'Analysis complete! Detected: {new_plant.name}', 'success')
            return redirect(url_for('result', plant_id=new_plant.id))
        except Exception as exc:
            db.session.rollback()
            flash(f'Upload failed: {exc}', 'error')

    return render_template('upload.html', user_email=current_user.email)


@app.route('/result/<int:plant_id>')
@login_required
def result(plant_id):
    plant = Plant.query.get_or_404(plant_id)
    if plant.user_id != current_user.id:
        flash('You are not authorized to view this plant.', 'error')
        return redirect(url_for('home'))

    care_tips = [tip.strip() for tip in (plant.care_tips or '').split('\n') if tip.strip()]
    plant_info = {
        'name': plant.name,
        'soil_type': plant.soil_type,
        'sunlight_hours': plant.sunlight_hours,
        'water_frequency': plant.water_frequency,
        'fertilizer_type': plant.fertilizer_type,
        'temperature': plant.temperature,
        'humidity': plant.humidity,
        'growth_milestone': plant.growth_milestone,
        'care_tips': care_tips,
        'detection_method': plant.detection_method,
    }

    return render_template(
        'result.html',
        plant=plant,
        plant_info=plant_info,
        image_url=plant.image_url,
    )


@app.route('/local_uploads/<filename>')
def serve_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/services')
def services():
    return render_template('services.html')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        if not name or not email or not message:
            flash('Please fill in all required fields.', 'error')
            return render_template('contact.html')

        contact_msg = ContactMessage(name=name, email=email, subject=subject, message=message)
        db.session.add(contact_msg)
        db.session.commit()
        flash('Thank you! Your message has been received. We will get back to you soon.', 'success')
        return redirect(url_for('contact'))

    return render_template('contact.html')


@app.route('/history')
@login_required
def history():
    user_plants = (
        Plant.query.filter_by(user_id=current_user.id)
        .order_by(Plant.created_at.desc())
        .all()
    )
    return render_template('history.html', plants=user_plants)


if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)
