from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime

# ReportLab imports
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from models import db, User, Report
from utils.ocr import extract_text
from utils.summarizer import summarize_text
from utils.translator import translate_text
from utils.tts import text_to_speech

# Helper to safe-string everything
def safe_text(text):
    if not text:
        return "No data available"
    return str(text).strip().replace("\n\n", "\n")

# Calculate absolute paths
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_DIR = os.path.join(os.path.dirname(BASE_DIR), 'database')
UPLOAD_DIR = os.path.join(os.path.dirname(BASE_DIR), 'frontend', 'static', 'uploads')

os.makedirs(DB_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__, 
            static_folder='../frontend/static', 
            template_folder='../templates')

app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(DB_DIR, 'database.db')}"
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    # RESET DB SCHEMA (Development only)
    # db.drop_all()
    db.create_all()

# --- Routes ---

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        if password != confirm_password:
            flash('Passwords do not match!')
            return redirect(url_for('signup'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered.')
            return redirect(url_for('signup'))
        new_user = User(name=name, email=email, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please login.')
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    reports_count = Report.query.filter_by(user_id=current_user.id).count()
    return render_template('dashboard.html', user=current_user, reports_count=reports_count)

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        file = request.files.get('file')
        language = request.form.get('language', 'English')
        if file and file.filename:
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            raw_text = extract_text(file_path)
            english_summary = summarize_text(raw_text)
            final_summary = translate_text(english_summary, language)
            
            # Parse for DB
            lines = final_summary.split('\n')
            p_name, r_type, s_point, cond, r_food, a_food = "Not detected", "General Health", "N/A", "Stable", "N/A", "N/A"
            for line in lines:
                if ':' in line:
                    key, val = line.split(':', 1)
                    val = val.strip()
                    k = key.lower()
                    if 'patient name' in k: p_name = val
                    elif 'report type' in k: r_type = val
                    elif 'summary' in k: s_point = val
                    elif 'condition' in k: cond = val
                    elif 'recommended' in k: r_food = val
                    elif 'avoid' in k: a_food = val

            new_report = Report(
                user_id=current_user.id, file_name=filename, patient_name=p_name,
                report_type=r_type, summary=s_point, condition=cond,
                recommended_food=r_food, avoid_food=a_food, language=language
            )
            db.session.add(new_report)
            db.session.commit()
            return jsonify({'success': True, 'summary': final_summary, 'id': new_report.id, 'language': language})
    return render_template('upload.html')

@app.route('/download_pdf/<int:report_id>')
@login_required
def download_pdf(report_id):
    report = Report.query.get_or_404(report_id)
    if report.user_id != current_user.id:
        return "Unauthorized", 403
    
    pdf_filename = f"report_{report_id}.pdf"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], pdf_filename)
    
    doc = SimpleDocTemplate(file_path, pagesize=A4)
    styles = getSampleStyleSheet()
    font_path = os.path.join(os.path.dirname(BASE_DIR), 'frontend', 'static', 'fonts', 'DejaVuSans.ttf')
    
    if os.path.exists(font_path):
        pdfmetrics.registerFont(TTFont('DejaVu', font_path))
        unicode_style = ParagraphStyle('UStyle', parent=styles['Normal'], fontName='DejaVu', fontSize=12, leading=14)
        heading_style = ParagraphStyle('UHead', parent=styles['Heading3'], fontName='DejaVu', fontSize=14, leading=16, spaceAfter=10)
    else:
        unicode_style, heading_style = styles['Normal'], styles['Heading3']

    content = [
        Paragraph("<b>MediScanner AI - Simplified Report</b>", heading_style), Spacer(1, 12),
        Paragraph(f"<b>Patient Name:</b> {safe_text(report.patient_name)}", unicode_style), Spacer(1, 10),
        Paragraph(f"<b>Report Type:</b> {safe_text(report.report_type)}", unicode_style), Spacer(1, 10),
        Paragraph(f"<b>Condition:</b> {safe_text(report.condition)}", unicode_style), Spacer(1, 10),
        Paragraph("<b>Summary:</b>", heading_style),
        Paragraph(safe_text(report.summary), unicode_style), Spacer(1, 12),
        Paragraph("<b>Recommended Food:</b>", heading_style),
        Paragraph(safe_text(report.recommended_food), unicode_style), Spacer(1, 12),
        Paragraph("<b>Food to Avoid:</b>", heading_style),
        Paragraph(safe_text(report.avoid_food), unicode_style)
    ]
    doc.build(content)
    return send_file(file_path, as_attachment=True)

@app.route('/history')
@login_required
def history():
    reports = Report.query.filter_by(user_id=current_user.id).order_by(Report.date.desc()).all()
    return render_template('history.html', reports=reports)

@app.route('/get_voice', methods=['POST'])
@login_required
def get_voice():
    data = request.json
    voice_file = text_to_speech(data.get('text'), data.get('language'), app.static_folder)
    if voice_file:
        return jsonify({'success': True, 'file_url': f'/static/uploads/{voice_file}'})
    return jsonify({'success': False})

if __name__ == '__main__':
    app.run(debug=True)
