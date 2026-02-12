"""
Module de gestion de la base de données PostgreSQL
"""
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime
from contextlib import contextmanager


class Database:
    """Classe pour gérer les connexions et opérations avec PostgreSQL"""
    
    def __init__(self):
        self.config = {
            'host': os.getenv('DB_HOST', 'postgres'),
            'port': os.getenv('DB_PORT', '5432'),
            'database': os.getenv('DB_NAME', 'flask_app'),
            'user': os.getenv('DB_USER', 'flask_user'),
            'password': os.getenv('DB_PASSWORD', 'flask_password')
        }
    
    @contextmanager
    def get_connection(self):
        """Context manager pour gérer les connexions à la base"""
        conn = None
        try:
            conn = psycopg2.connect(**self.config)
            yield conn
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()
    
    def test_connection(self):
        """Teste la connexion à la base de données"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute('SELECT version();')
                    version = cur.fetchone()[0]
                    print(f"✓ Connexion PostgreSQL réussie: {version}")
                    return True
        except Exception as e:
            print(f"✗ Erreur de connexion PostgreSQL: {e}")
            return False
    
    def insert_message(self, environment, message):
        """
        Insère un nouveau message dans la base de données
        
        Args:
            environment (str): Environnement (dev/prod)
            message (str): Contenu du message
            
        Returns:
            int: ID du message inséré ou None en cas d'erreur
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO messages (environment, message, created_at)
                        VALUES (%s, %s, %s)
                        RETURNING id
                        """,
                        (environment, message, datetime.now())
                    )
                    message_id = cur.fetchone()[0]
                    print(f"✓ Message inséré en base (ID: {message_id})")
                    return message_id
        except Exception as e:
            print(f"✗ Erreur lors de l'insertion du message: {e}")
            return None
    
    def get_all_messages(self, limit=100, environment=None):
        """
        Récupère tous les messages de la base
        
        Args:
            limit (int): Nombre maximum de messages à récupérer
            environment (str): Filtre optionnel sur l'environnement
            
        Returns:
            list: Liste des messages (dict) ou liste vide en cas d'erreur
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    if environment:
                        cur.execute(
                            """
                            SELECT id, environment, message, created_at
                            FROM messages
                            WHERE environment = %s
                            ORDER BY created_at DESC
                            LIMIT %s
                            """,
                            (environment, limit)
                        )
                    else:
                        cur.execute(
                            """
                            SELECT id, environment, message, created_at
                            FROM messages
                            ORDER BY created_at DESC
                            LIMIT %s
                            """,
                            (limit,)
                        )
                    messages = cur.fetchall()
                    return [dict(msg) for msg in messages]
        except Exception as e:
            print(f"✗ Erreur lors de la récupération des messages: {e}")
            return []
    
    def get_message_count(self, environment=None):
        """
        Compte le nombre total de messages
        
        Args:
            environment (str): Filtre optionnel sur l'environnement
            
        Returns:
            int: Nombre de messages
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    if environment:
                        cur.execute(
                            "SELECT COUNT(*) FROM messages WHERE environment = %s",
                            (environment,)
                        )
                    else:
                        cur.execute("SELECT COUNT(*) FROM messages")
                    count = cur.fetchone()[0]
                    return count
        except Exception as e:
            print(f"✗ Erreur lors du comptage des messages: {e}")
            return 0
    
    def delete_all_messages(self):
        """
        Supprime tous les messages (utile pour reset en dev)
        
        Returns:
            bool: True si succès, False sinon
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM messages")
                    print("✓ Tous les messages ont été supprimés")
                    return True
        except Exception as e:
            print(f"✗ Erreur lors de la suppression: {e}")
            return False


# Instance globale (singleton)
db = Database()


def init_db_connection():
    """Initialise et teste la connexion à la base de données"""
    import time
    max_retries = 5
    retry_delay = 2
    
    for attempt in range(max_retries):
        print(f"Tentative de connexion à PostgreSQL ({attempt + 1}/{max_retries})...")
        if db.test_connection():
            return True
        
        if attempt < max_retries - 1:
            print(f"Nouvelle tentative dans {retry_delay} secondes...")
            time.sleep(retry_delay)
    
    print("✗ Impossible de se connecter à PostgreSQL après plusieurs tentatives")
    return False