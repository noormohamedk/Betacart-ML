#!/usr/bin/env python3
# -*- coding: utf-8 -*-


import sqlite3
import os
import sys
from datetime import datetime

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

DB_FILE = 'product_classification.db'

def print_separator(title=""):
   
    if title:
        print(f"\n{'='*70}")
        print(f"  {title}")
        print('='*70)
    else:
        print('='*70)

def check_database_exists():
    
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file '{DB_FILE}' not found!")
        print(f"   Run the app first to create the database: streamlit run app.py")
        return False
    return True

def get_connection():
    
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def view_all_users():
    
    print_separator("👥 ALL USERS")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT user_id, username, email, created_at, last_login
        FROM users
        ORDER BY user_id
    ''')
    
    users = cursor.fetchall()
    
    if users:
        print(f"\nTotal Users: {len(users)}\n")
        for user in users:
            print(f"ID: {user['user_id']}")
            print(f"  Username: {user['username']}")
            print(f"  Email: {user['email'] or 'Not provided'}")
            print(f"  Created: {user['created_at']}")
            print(f"  Last Login: {user['last_login'] or 'Never'}")
            print()
    else:
        print("\n⚠️  No users found in database")
    
    conn.close()

def view_all_predictions():
    """Display all predictions"""
    print_separator("🤖 ALL PREDICTIONS")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p.prediction_id, p.user_id, u.username, p.image_name, 
               p.predicted_class, p.confidence_score, p.created_at
        FROM predictions p
        JOIN users u ON p.user_id = u.user_id
        ORDER BY p.created_at DESC
    ''')
    
    predictions = cursor.fetchall()
    
    if predictions:
        print(f"\nTotal Predictions: {len(predictions)}\n")
        for pred in predictions:
            print(f"Prediction ID: {pred['prediction_id']}")
            print(f"  User: {pred['username']} (ID: {pred['user_id']})")
            print(f"  Image: {pred['image_name']}")
            print(f"  Predicted: {pred['predicted_class']}")
            print(f"  Confidence: {pred['confidence_score']:.2f}%")
            print(f"  When: {pred['created_at']}")
            print()
    else:
        print("\n⚠️  No predictions found in database")
    
    conn.close()

def view_user_stats():
    """Display user statistics"""
    print_separator("📊 USER STATISTICS")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT u.username, s.total_predictions, s.last_prediction_at
        FROM user_stats s
        JOIN users u ON s.user_id = u.user_id
        ORDER BY s.total_predictions DESC
    ''')
    
    stats = cursor.fetchall()
    
    if stats:
        print(f"\nTotal Users with Stats: {len(stats)}\n")
        for stat in stats:
            print(f"User: {stat['username']}")
            print(f"  Total Predictions: {stat['total_predictions']}")
            print(f"  Last Prediction: {stat['last_prediction_at'] or 'Never'}")
            print()
    else:
        print("\n⚠️  No statistics found")
    
    conn.close()

def view_predictions_by_user(username):
    """Display predictions for a specific user"""
    print_separator(f"🔍 PREDICTIONS BY USER: {username}")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p.prediction_id, p.image_name, p.predicted_class, 
               p.confidence_score, p.created_at
        FROM predictions p
        JOIN users u ON p.user_id = u.user_id
        WHERE u.username = ?
        ORDER BY p.created_at DESC
    ''', (username,))
    
    predictions = cursor.fetchall()
    
    if predictions:
        print(f"\nTotal Predictions for {username}: {len(predictions)}\n")
        for pred in predictions:
            print(f"ID: {pred['prediction_id']} | {pred['predicted_class']} | {pred['confidence_score']:.2f}% | {pred['created_at']}")
    else:
        print(f"\n⚠️  No predictions found for user '{username}'")
    
    conn.close()

def view_database_summary():
    """Display summary statistics"""
    print_separator("📈 DATABASE SUMMARY")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Count users
    cursor.execute('SELECT COUNT(*) as count FROM users')
    total_users = cursor.fetchone()['count']
    
    # Count predictions
    cursor.execute('SELECT COUNT(*) as count FROM predictions')
    total_predictions = cursor.fetchone()['count']
    
    # Count sessions
    cursor.execute('SELECT COUNT(*) as count FROM sessions')
    total_sessions = cursor.fetchone()['count']
    
    # Most common prediction
    cursor.execute('''
        SELECT predicted_class, COUNT(*) as count
        FROM predictions
        GROUP BY predicted_class
        ORDER BY count DESC
        LIMIT 1
    ''')
    most_common = cursor.fetchone()
    
    # Most active user
    cursor.execute('''
        SELECT u.username, COUNT(p.prediction_id) as count
        FROM users u
        LEFT JOIN predictions p ON u.user_id = p.user_id
        GROUP BY u.user_id
        ORDER BY count DESC
        LIMIT 1
    ''')
    most_active = cursor.fetchone()
    
    print(f"""
Database File: {DB_FILE}
File Size: {os.path.getsize(DB_FILE) / 1024:.2f} KB

📊 Statistics:
  • Total Users: {total_users}
  • Total Predictions: {total_predictions}
  • Total Sessions: {total_sessions}
  • Most Common Prediction: {most_common['predicted_class'] if most_common else 'N/A'} ({most_common['count'] if most_common else 0} times)
  • Most Active User: {most_active['username'] if most_active and most_active['count'] > 0 else 'N/A'} ({most_active['count'] if most_active else 0} predictions)
    """)
    
    conn.close()

def interactive_menu():
    """Interactive menu for viewing database"""
    if not check_database_exists():
        return
    
    print_separator("🗄️  DATABASE VIEWER")
    print("\nDatabase File:", DB_FILE)
    print("Type: SQLite")
    
    while True:
        print("\n" + "─"*70)
        print("Options:")
        print("  1. View Database Summary")
        print("  2. View All Users")
        print("  3. View All Predictions")
        print("  4. View User Statistics")
        print("  5. View Predictions by Username")
        print("  6. Exit")
        print("─"*70)
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            view_database_summary()
        elif choice == '2':
            view_all_users()
        elif choice == '3':
            view_all_predictions()
        elif choice == '4':
            view_user_stats()
        elif choice == '5':
            username = input("Enter username: ").strip()
            if username:
                view_predictions_by_user(username)
            else:
                print("⚠️  Username cannot be empty")
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-6")

def main():
    """Main function"""
    import sys
    
    if not check_database_exists():
        return
    
    # If command line arguments provided
    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        if cmd == 'summary':
            view_database_summary()
        elif cmd == 'users':
            view_all_users()
        elif cmd == 'predictions':
            view_all_predictions()
        elif cmd == 'stats':
            view_user_stats()
        elif cmd == 'user' and len(sys.argv) > 2:
            view_predictions_by_user(sys.argv[2])
        else:
            print("Usage:")
            print("  python view_database.py              # Interactive mode")
            print("  python view_database.py summary      # Show summary")
            print("  python view_database.py users        # Show all users")
            print("  python view_database.py predictions  # Show all predictions")
            print("  python view_database.py stats        # Show statistics")
            print("  python view_database.py user <name>  # Show user's predictions")
    else:
        # Interactive mode
        interactive_menu()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Exited by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")

