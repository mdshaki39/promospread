from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import os
import json
from datetime import datetime

from config import Config
from database.db_manager import DatabaseManager
from engines.image_generator import ImageGenerator
from engines.caption_generator import CaptionGenerator
from engines.social_poster import SocialPoster
from engines.email_engine import EmailEngine
from engines.scheduler import PostingScheduler

# Initialize Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
CORS(app)

# Initialize SocketIO for real-time updates
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Initialize components
db = DatabaseManager()
img_gen = ImageGenerator()
cap_gen = CaptionGenerator()
poster = SocialPoster(db, img_gen, cap_gen)
email_engine = EmailEngine(db, cap_gen)
scheduler = PostingScheduler(db, poster, email_engine, socketio)

# Ensure directories exist
os.makedirs(Config.GENERATED_IMAGES_PATH, exist_ok=True)
os.makedirs('templates', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)

# ==================== ROUTES ====================

@app.route('/')
def dashboard():
    stats = db.get_dashboard_stats()
    links = db.get_all_links()
    return render_template('index.html', stats=stats, links=links)

@app.route('/add-link', methods=['GET', 'POST'])
def add_link():
    if request.method == 'POST':
        url = request.form.get('url', '').strip()
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        
        if url:
            link_id = db.add_link(url, title, description)
            
            # Auto-start if scheduler is running
            if scheduler.is_running:
                scheduler.add_link_to_schedule(link_id)
            
            return redirect(url_for('dashboard'))
    
    return render_template('add_link.html')

@app.route('/live')
def live_updates():
    return render_template('live.html')

@app.route('/history')
def history():
    dates = db.get_history_dates()
    return render_template('history.html', dates=dates)

# ==================== API ROUTES ====================

@app.route('/api/stats')
def api_stats():
    return jsonify(db.get_dashboard_stats())

@app.route('/api/links')
def api_links():
    return jsonify(db.get_all_links())

@app.route('/api/links/<int:link_id>')
def api_link_detail(link_id):
    link = db.get_link(link_id)
    posts = db.get_posts_by_link(link_id, limit=50)
    emails = db.get_emails_by_link(link_id, limit=50)
    return jsonify({
        'link': link,
        'posts': posts,
        'emails': emails
    })

@app.route('/api/add-link', methods=['POST'])
def api_add_link():
    data = request.json
    url = data.get('url', '').strip()
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    link_id = db.add_link(url, title, description)
    
    if scheduler.is_running:
        scheduler.add_link_to_schedule(link_id)
    
    return jsonify({
        'success': True, 
        'link_id': link_id,
        'message': f'Link added and {"scheduled" if scheduler.is_running else "ready"}'
    })

@app.route('/api/link/<int:link_id>/pause', methods=['POST'])
def api_pause_link(link_id):
    db.pause_link(link_id)
    scheduler.remove_link_from_schedule(link_id)
    return jsonify({'success': True, 'message': 'Link paused'})

@app.route('/api/link/<int:link_id>/resume', methods=['POST'])
def api_resume_link(link_id):
    db.resume_link(link_id)
    if scheduler.is_running:
        scheduler.add_link_to_schedule(link_id)
    return jsonify({'success': True, 'message': 'Link resumed'})

@app.route('/api/link/<int:link_id>/delete', methods=['POST'])
def api_delete_link(link_id):
    db.delete_link(link_id)
    scheduler.remove_link_from_schedule(link_id)
    return jsonify({'success': True, 'message': 'Link deleted'})

@app.route('/api/start', methods=['POST'])
def api_start_scheduler():
    scheduler.start()
    return jsonify({'success': True, 'message': 'Scheduler started'})

@app.route('/api/stop', methods=['POST'])
def api_stop_scheduler():
    scheduler.stop()
    return jsonify({'success': True, 'message': 'Scheduler stopped'})

@app.route('/api/scheduler-status')
def api_scheduler_status():
    return jsonify(scheduler.get_status())

@app.route('/api/recent-posts')
def api_recent_posts():
    limit = request.args.get('limit', 50, type=int)
    return jsonify(db.get_recent_posts(limit))

@app.route('/api/activity-log')
def api_activity_log():
    limit = request.args.get('limit', 100, type=int)
    return jsonify(db.get_activity_log(limit))

@app.route('/api/history/<date_str>')
def api_history_by_date(date_str):
    return jsonify(db.get_activity_by_date(date_str))

@app.route('/api/history-dates')
def api_history_dates():
    return jsonify(db.get_history_dates())

@app.route('/api/email-stats')
def api_email_stats():
    return jsonify({
        'total_in_db': db.get_email_count(),
        'total_sent': db.get_dashboard_stats()['total_emails_sent']
    })

# Serve generated images
@app.route('/generated/<filename>')
def serve_generated_image(filename):
    return send_from_directory(Config.GENERATED_IMAGES_PATH, filename)

# ==================== SOCKET EVENTS ====================

@socketio.on('connect')
def handle_connect():
    stats = db.get_dashboard_stats()
    stats['scheduler'] = scheduler.get_status()
    emit('initial_stats', stats)

@socketio.on('request_stats')
def handle_request_stats():
    stats = db.get_dashboard_stats()
    stats['scheduler'] = scheduler.get_status()
    emit('stats_update', stats)

@socketio.on('start_scheduler')
def handle_start_scheduler():
    scheduler.start()
    emit('scheduler_started', {'message': 'Started'})

@socketio.on('stop_scheduler')
def handle_stop_scheduler():
    scheduler.stop()
    emit('scheduler_stopped', {'message': 'Stopped'})

def create_app():
    return app, socketio