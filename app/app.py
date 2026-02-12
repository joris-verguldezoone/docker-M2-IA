from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import os
from datetime import datetime
from database import db, init_db_connection

app = Flask(__name__)

# Récupération de l'environnement (dev ou prod)
ENV = os.getenv('ENVIRONMENT', 'dev')

# Configuration des chemins selon l'environnement
DATA_DIR = '/data'

IMAGE_PATH = os.path.join(DATA_DIR, 'background.jpg')
MESSAGES_FILE = os.path.join(DATA_DIR, 'messages.txt')

@app.route('/')
def index():
    # Lire les messages existants
    messages = []
    if os.path.exists(MESSAGES_FILE):
        with open(MESSAGES_FILE, 'r', encoding='utf-8') as f:
            messages = f.readlines()
    
    # Vérifier si l'image existe
    image_exists = os.path.exists(IMAGE_PATH)
    db_messages = db.get_all_messages(limit=100, environment=ENV)

    return render_template(
    'index.html',
    messages=messages,
    db_messages=db_messages,
    env=ENV,
    image_exists=image_exists
    )


@app.route('/data/<path:filename>')
def serve_data(filename):
    """Route pour servir les fichiers depuis /data"""
    return send_from_directory(DATA_DIR, filename)

@app.route('/post', methods=['POST'])
def post_message():
    message = request.form.get('message', '').strip()
    
    if message:
        # Créer le répertoire de données s'il n'existe pas
        os.makedirs(DATA_DIR, exist_ok=True)
        
        # Ajouter le message avec timestamp
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        full_message = f"[{timestamp}] [{ENV}] {message}\n"
        
        # Append au fichier
        with open(MESSAGES_FILE, 'a', encoding='utf-8') as f:
            f.write(full_message)

        db.insert_message(
            environment=ENV,
            message=message
        )
    
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Créer le répertoire de données au démarrage
    init_db_connection()

    os.makedirs(DATA_DIR, exist_ok=True)
    
    print(f"Environment: {ENV}")
    print(f"Data directory: {DATA_DIR}")
    print(f"Image exists: {os.path.exists(IMAGE_PATH)}")
    
    # Lancer l'app
    app.run(host='0.0.0.0', port=5000, debug=(ENV == 'dev'))