import sqlite3
import hashlib
import os
from datetime import datetime
import json

class Database:
    def __init__(self, db_name='product_classification.db'):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        
        conn = sqlite3.connect(self.db_name, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                image_name TEXT,
                predicted_class TEXT NOT NULL,
                confidence_score REAL NOT NULL,
                all_probabilities TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_stats (
                user_id INTEGER PRIMARY KEY,
                total_predictions INTEGER DEFAULT 0,
                last_prediction_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username, password, email=None):
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            password_hash = self.hash_password(password)
            
            cursor.execute('''
                INSERT INTO users (username, password_hash, email)
                VALUES (?, ?, ?)
            ''', (username, password_hash, email))
            
            user_id = cursor.lastrowid
            
            
            cursor.execute('''
                INSERT INTO user_stats (user_id, total_predictions)
                VALUES (?, 0)
            ''', (user_id,))
            
            conn.commit()
            conn.close()
            return True, "User created successfully!"
        except sqlite3.IntegrityError:
            return False, "Username or email already exists!"
        except Exception as e:
            return False, f"Error creating user: {str(e)}"
    
    def authenticate_user(self, username, password):

        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            password_hash = self.hash_password(password)
            
            cursor.execute('''
                SELECT user_id, username, email
                FROM users
                WHERE username = ? AND password_hash = ?
            ''', (username, password_hash))
            
            user = cursor.fetchone()
            
            if user:
                
                cursor.execute('''
                    UPDATE users
                    SET last_login = CURRENT_TIMESTAMP
                    WHERE user_id = ?
                ''', (user['user_id'],))
                conn.commit()
                
                user_dict = {
                    'user_id': user['user_id'],
                    'username': user['username'],
                    'email': user['email']
                }
                conn.close()
                return True, user_dict
            else:
                conn.close()
                return False, "Invalid username or password"
        except Exception as e:
            return False, f"Authentication error: {str(e)}"
    
    def log_prediction(self, user_id, image_name, predicted_class, confidence_score, all_probabilities):
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            
            probs_json = json.dumps(all_probabilities)
            
            cursor.execute('''
                INSERT INTO predictions 
                (user_id, image_name, predicted_class, confidence_score, all_probabilities)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, image_name, predicted_class, confidence_score, probs_json))
            
            
            cursor.execute('''
                UPDATE user_stats
                SET total_predictions = total_predictions + 1,
                    last_prediction_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (user_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error logging prediction: {e}")
            return False
    
    def get_user_predictions(self, user_id, limit=10):
        """Get prediction history for a user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT prediction_id, image_name, predicted_class, 
                       confidence_score, all_probabilities, created_at
                FROM predictions
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (user_id, limit))
            
            predictions = cursor.fetchall()
            conn.close()
            
            result = []
            for pred in predictions:
                result.append({
                    'prediction_id': pred['prediction_id'],
                    'image_name': pred['image_name'],
                    'predicted_class': pred['predicted_class'],
                    'confidence_score': pred['confidence_score'],
                    'all_probabilities': json.loads(pred['all_probabilities']),
                    'created_at': pred['created_at']
                })
            return result
        except Exception as e:
            print(f"Error fetching predictions: {e}")
            return []
    
    def get_user_stats(self, user_id):
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT total_predictions, last_prediction_at
                FROM user_stats
                WHERE user_id = ?
            ''', (user_id,))
            
            stats = cursor.fetchone()
            conn.close()
            
            if stats:
                return {
                    'total_predictions': stats['total_predictions'],
                    'last_prediction_at': stats['last_prediction_at']
                }
            return None
        except Exception as e:
            print(f"Error fetching stats: {e}")
            return None
    
    def get_all_users_count(self):
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) as count FROM users')
            result = cursor.fetchone()
            conn.close()
            
            return result['count']
        except Exception as e:
            print(f"Error counting users: {e}")
            return 0
    
    def get_total_predictions_count(self):
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) as count FROM predictions')
            result = cursor.fetchone()
            conn.close()
            
            return result['count']
        except Exception as e:
            print(f"Error counting predictions: {e}")
            return 0

