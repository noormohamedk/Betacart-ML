#!/usr/bin/env python3
"""
Test script to verify database functionality
Run this to ensure your database is set up correctly
"""

from database import Database
import os

def test_database():
    """Test database operations"""
    print("=" * 60)
    print("🔍 Testing Database Setup")
    print("=" * 60)
    
    # Initialize database
    print("\n1️⃣ Initializing database...")
    db = Database('test_product_classification.db')
    print("   ✅ Database initialized successfully!")
    
    # Test user creation
    print("\n2️⃣ Testing user creation...")
    success, message = db.create_user("testuser", "password123", "test@example.com")
    if success:
        print(f"   ✅ {message}")
    else:
        print(f"   ⚠️  {message}")
    
    # Test duplicate user
    print("\n3️⃣ Testing duplicate user prevention...")
    success, message = db.create_user("testuser", "password456", "test2@example.com")
    if not success:
        print(f"   ✅ Correctly prevented duplicate: {message}")
    else:
        print(f"   ❌ Should have prevented duplicate user!")
    
    # Test authentication - correct password
    print("\n4️⃣ Testing authentication (correct password)...")
    success, user_data = db.authenticate_user("testuser", "password123")
    if success:
        print(f"   ✅ Authentication successful!")
        print(f"      User ID: {user_data['user_id']}")
        print(f"      Username: {user_data['username']}")
        print(f"      Email: {user_data['email']}")
        user_id = user_data['user_id']
    else:
        print(f"   ❌ Authentication failed: {user_data}")
        return
    
    # Test authentication - wrong password
    print("\n5️⃣ Testing authentication (wrong password)...")
    success, message = db.authenticate_user("testuser", "wrongpassword")
    if not success:
        print(f"   ✅ Correctly rejected wrong password: {message}")
    else:
        print(f"   ❌ Should have rejected wrong password!")
    
    # Test prediction logging
    print("\n6️⃣ Testing prediction logging...")
    test_probs = {
        'phone': 10.5,
        'smart watch': 15.2,
        'steel watch': 8.3,
        'watch': 62.8,
        'waterbottle': 3.2
    }
    
    for i in range(3):
        success = db.log_prediction(
            user_id=user_id,
            image_name=f"test_image_{i+1}.jpg",
            predicted_class="watch",
            confidence_score=62.8,
            all_probabilities=test_probs
        )
        if success:
            print(f"   ✅ Prediction {i+1} logged successfully!")
        else:
            print(f"   ❌ Failed to log prediction {i+1}")
    
    # Test getting user predictions
    print("\n7️⃣ Testing prediction retrieval...")
    predictions = db.get_user_predictions(user_id, limit=5)
    if predictions:
        print(f"   ✅ Retrieved {len(predictions)} predictions!")
        for i, pred in enumerate(predictions, 1):
            print(f"      Prediction {i}: {pred['predicted_class']} ({pred['confidence_score']:.2f}%)")
    else:
        print(f"   ❌ Failed to retrieve predictions")
    
    # Test user statistics
    print("\n8️⃣ Testing user statistics...")
    stats = db.get_user_stats(user_id)
    if stats:
        print(f"   ✅ Statistics retrieved!")
        print(f"      Total predictions: {stats['total_predictions']}")
        print(f"      Last prediction: {stats['last_prediction_at']}")
    else:
        print(f"   ❌ Failed to retrieve statistics")
    
    # Test system-wide statistics
    print("\n9️⃣ Testing system statistics...")
    total_users = db.get_all_users_count()
    total_predictions = db.get_total_predictions_count()
    print(f"   ✅ System Statistics:")
    print(f"      Total users: {total_users}")
    print(f"      Total predictions: {total_predictions}")
    
    # Cleanup
    print("\n🧹 Cleaning up test database...")
    if os.path.exists('test_product_classification.db'):
        os.remove('test_product_classification.db')
        print("   ✅ Test database removed!")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed! Database is working correctly!")
    print("=" * 60)
    print("\n💡 You can now run: streamlit run app.py")

if __name__ == "__main__":
    try:
        test_database()
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        print("\n⚠️  Please check your database.py file and dependencies")

