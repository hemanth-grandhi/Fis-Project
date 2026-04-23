import os
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, session, g, send_from_directory

from config.config import DATABASE, HOST, PORT, SECRET_KEY

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = BASE_DIR / 'frontend' / 'templates'
STATIC_DIR = BASE_DIR / 'frontend' / 'static'
DATABASE_PATH = Path(DATABASE).resolve()

def env_flag(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.lower() in {'1', 'true', 'yes', 'on'}

app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR)
)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', SECRET_KEY)
app.config['DEBUG'] = env_flag('FLASK_DEBUG', False)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
        db = g._database = sqlite3.connect(DATABASE_PATH)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.errorhandler(404)
def static_image_fallback(error):
    requested_path = request.path[len('/static/'):] if request.path.startswith('/static/') else ''
    fallback_path = STATIC_DIR / 'images' / requested_path
    if request.path.startswith('/static/') and fallback_path.is_file():
        return send_from_directory(STATIC_DIR / 'images', requested_path)
    return 'Not Found', 404

def init_db():
    with app.app_context():
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE,
                timestamp DATETIME,
                visited INTEGER DEFAULT 0,
                email_entered TEXT,
                password_entered TEXT
            )
        ''')
        db.commit()

@app.route('/')
def portal():
    # Mark user as having visited
    if 'session_id' not in session:
        session['session_id'] = os.urandom(16).hex()
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO interactions (session_id, timestamp, visited)
            VALUES (?, ?, 1)
        ''', (session['session_id'], datetime.now()))
        db.commit()
    return render_template('portal.html')

@app.route('/login', methods=['GET', 'POST'])
def login_email():
    if request.method == 'POST':
        email = request.form.get('email')
        if email:
            session['email'] = email
            db = get_db()
            cursor = db.cursor()
            cursor.execute('''
                UPDATE interactions SET email_entered = ? WHERE session_id = ?
            ''', (email, session.get('session_id', 'unknown')))
            db.commit()
            return redirect(url_for('login_password'))
    return render_template('login_email.html')

@app.route('/login/password', methods=['GET', 'POST'])
def login_password():
    email = session.get('email', 'user@example.com')
    if request.method == 'POST':
        password = request.form.get('password')
        if password:
            db = get_db()
            cursor = db.cursor()
            cursor.execute('''
                UPDATE interactions SET password_entered = ? WHERE session_id = ?
            ''', (password, session.get('session_id', 'unknown')))
            db.commit()
            return redirect(url_for('awareness'))
    return render_template('login_password.html', email=email)

@app.route('/awareness')
def awareness():
    return render_template('awareness.html')

@app.route('/admin')
def dashboard():
    db = get_db()
    cursor = db.cursor()
    
    # Get stats
    cursor.execute('SELECT COUNT(*) FROM interactions WHERE visited = 1')
    total_visited = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM interactions WHERE email_entered IS NOT NULL')
    total_emails = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM interactions WHERE password_entered IS NOT NULL')
    total_passwords = cursor.fetchone()[0]
    
    # Get raw data for the table
    cursor.execute('SELECT * FROM interactions ORDER BY timestamp DESC')
    records = cursor.fetchall()

    return render_template('dashboard.html', 
                           total_visited=total_visited, 
                           total_emails=total_emails, 
                           total_passwords=total_passwords,
                           records=records)

init_db()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', PORT))
    host = os.environ.get('HOST', HOST)
    app.run(debug=app.config['DEBUG'], host=host, port=port)
