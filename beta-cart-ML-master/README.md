# Product Classification AI with User Authentication

A multi-user AI-powered product classification system built with Streamlit, PyTorch, and SQLite. Users can register, login, and use the AI model to classify product images with their requests and predictions stored in a database.

## Features

### User Authentication
- **User Registration**: Create an account with username and password
- **Secure Login**: SHA-256 password hashing for security
- **Session Management**: Persistent user sessions
- **Multi-user Support**: Multiple users can use the system independently

### AI Model Integration
- **Product Classification**: Classifies images into 5 categories:
  - Phone
  - Smart Watch
  - Steel Watch
  - Watch
  - Water Bottle
- **Confidence Scores**: Shows prediction confidence for all classes
- **Real-time Predictions**: Instant image analysis using ResNet18

### Database Storage
- **User Management**: All users stored in SQLite database
- **Prediction Logging**: Every AI request and response is logged
- **User Tracking**: Each prediction is linked to the requesting user
- **Prediction History**: Users can view their past predictions
- **Statistics**: Track total predictions per user

## Database Schema

### Tables:
1. **users**: User credentials and information
2. **predictions**: AI model predictions with user linkage
3. **sessions**: User session management
4. **user_stats**: User statistics and metrics

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd beta-cart-ML-main
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Ensure you have the trained model file:
```
product_resnet.pth
```

## Usage

1. Run the Streamlit app:
```bash
streamlit run app.py
```

2. Open your browser and navigate to `http://localhost:8501`

3. **Sign Up**: Create a new account with username and password

4. **Login**: Use your credentials to access the AI model

5. **Upload Image**: Upload a product image for classification

6. **View History**: Check your previous predictions in the history tab

## How It Works

### User Flow:
1. User registers/logs in
2. User uploads a product image
3. Image is sent to the AI model
4. Model processes the image and returns predictions
5. Prediction is stored in database with user ID
6. User can view their prediction history

### Database Flow:
```
User Request → Authentication → AI Model → Prediction
                    ↓                          ↓
              User Database            Predictions Database
```

## File Structure

```
beta-cart-ML-main/
├── app.py                          # Main Streamlit application
├── database.py                     # Database operations and management
├── product_resnet.pth              # Trained ResNet18 model
├── requirements.txt                # Python dependencies
├── README.md                       # This file
└── product_classification.db       # SQLite database (auto-generated)
```

## Key Features

### For Users:
- Secure authentication system
- Personal prediction history
- User statistics dashboard
- Easy-to-use interface

### For Administrators:
- Centralized user management
- All predictions logged and traceable
- User activity tracking
- Scalable database design

## Security

- Passwords are hashed using SHA-256
- SQL injection protection through parameterized queries
- Session state management for secure user sessions

## Technologies Used

- **Frontend**: Streamlit
- **AI Model**: PyTorch (ResNet18)
- **Database**: SQLite3
- **Authentication**: Custom implementation with SHA-256
- **Image Processing**: PIL (Pillow)

## Future Enhancements

- Admin dashboard for user management
- Model retraining interface
- Image upload history with thumbnails
- Export prediction reports
- API endpoint for programmatic access
- Email verification
- Password reset functionality

## Notes

- The database file `product_classification.db` will be automatically created on first run
- Each user's predictions are private and only visible to them
- The AI model should be retrained with transfer learning (pretrained=True) for better accuracy on diverse images

## Support

For issues or questions, please create an issue in the repository.

