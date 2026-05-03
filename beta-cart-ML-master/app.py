import streamlit as st
import torch
import torchvision.transforms as transforms
import torchvision.models as models
from PIL import Image
import os
from database import Database
from datetime import datetime
from collections import Counter


st.set_page_config(
    page_title="VisionAI Pro | AI Product Intelligence",
    page_icon="⚡",
    layout="wide"
)


st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Playfair+Display:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&display=swap');
    
    * {
        font-family: 'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        transition: background-color 0.3s ease, color 0.3s ease, border-color 0.3s ease;
    }
    
    /* Dark theme base */
    .main {
        background: #0a0e27;
        background-image: 
            radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.15) 0px, transparent 50%),
            radial-gradient(at 100% 0%, rgba(139, 92, 246, 0.15) 0px, transparent 50%),
            radial-gradient(at 100% 100%, rgba(59, 130, 246, 0.15) 0px, transparent 50%),
            radial-gradient(at 0% 100%, rgba(139, 92, 246, 0.15) 0px, transparent 50%);
        color: #e2e8f0;
        padding: 0;
    }
    
    /* Elegant Headers */
    .main-header {
        font-size: 4rem;
        font-weight: 300;
        text-align: center;
        margin: 3rem 0 1rem 0;
        line-height: 1.2;
    }
    
    .main-header .italic {
        font-family: 'Playfair Display', serif;
        font-style: italic;
        font-weight: 400;
        color: #94a3b8;
        display: block;
        font-size: 3.5rem;
    }
    
    .main-header .bold {
        font-weight: 700;
        color: #e2e8f0;
        display: block;
        font-size: 4.5rem;
        letter-spacing: -2px;
    }
    
    .sub-header {
        font-size: 0.875rem;
        text-align: center;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 3px;
        font-weight: 500;
        margin-bottom: 2rem;
    }
    
    /* Glassmorphic cards */
    .glass-card {
        background: rgba(15, 23, 42, 0.6);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        padding: 2.5rem;
        border: 1px solid rgba(59, 130, 246, 0.2);
        box-shadow: 
            0 0 0 1px rgba(59, 130, 246, 0.1),
            0 20px 40px rgba(0, 0, 0, 0.4);
        margin-bottom: 2rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .glass-card:hover {
        border-color: rgba(59, 130, 246, 0.4);
        transform: translateY(-4px);
        box-shadow: 
            0 0 0 1px rgba(59, 130, 246, 0.2),
            0 30px 60px rgba(0, 0, 0, 0.6),
            0 0 80px rgba(59, 130, 246, 0.15);
    }
    
    /* AI Result card */
    .prediction-box {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(139, 92, 246, 0.15) 100%);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        padding: 3rem;
        text-align: center;
        border: 1px solid rgba(59, 130, 246, 0.3);
        box-shadow: 
            0 0 0 1px rgba(59, 130, 246, 0.1),
            0 30px 60px rgba(0, 0, 0, 0.5),
            inset 0 0 80px rgba(59, 130, 246, 0.05);
        margin: 2rem 0;
        position: relative;
        overflow: hidden;
    }
    
    .prediction-box::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(59, 130, 246, 0.1) 0%, transparent 70%);
        animation: rotate 10s linear infinite;
    }
    
    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    .prediction-label {
        font-size: 0.875rem;
        font-weight: 600;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 1.5rem;
        position: relative;
        z-index: 2;
    }
    
    .prediction-result {
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 1rem 0;
        text-transform: capitalize;
        position: relative;
        z-index: 2;
        letter-spacing: -1px;
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        display: block;
        margin-bottom: 0.5rem;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .stat-label {
        font-size: 0.875rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 500;
    }
    
    /* Analytics Card Styles */
    .analytics-card {
        background: rgba(15, 23, 42, 0.6);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 2rem;
        border: 1px solid rgba(59, 130, 246, 0.2);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        margin-bottom: 1.5rem;
        transition: all 0.3s ease;
    }
    
    .analytics-card:hover {
        border-color: rgba(59, 130, 246, 0.4);
        transform: translateY(-2px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
    }
    
    .analytics-card h3 {
        color: #e2e8f0;
        font-size: 1.25rem;
        margin-bottom: 1.5rem;
        font-weight: 600;
    }
    
    .analytics-metric {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.75rem 0;
        border-bottom: 1px solid rgba(59, 130, 246, 0.1);
    }
    
    .analytics-metric:last-child {
        border-bottom: none;
    }
    
    .metric-label {
        color: #94a3b8;
        font-size: 0.9375rem;
        font-weight: 500;
    }
    
    .metric-value {
        color: #60a5fa;
        font-size: 1.125rem;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
    }
    
    /* Buttons */
    .stButton button {
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border: none;
        font-size: 0.9375rem;
        padding: 0.875rem 1.5rem;
    }
    
    /* Form elements */
    .stTextInput input {
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(59, 130, 246, 0.2) !important;
        border-radius: 12px;
        padding: 0.875rem 1rem;
        font-size: 0.9375rem;
        color: #e2e8f0 !important;
        transition: all 0.3s ease;
    }
    
    .stTextInput input:focus {
        border-color: rgba(59, 130, 246, 0.5) !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
        background: rgba(15, 23, 42, 0.8) !important;
    }
    
    .stTextInput input::placeholder {
        color: #64748b;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(15, 23, 42, 0.4);
        backdrop-filter: blur(20px);
        border: 2px dashed rgba(59, 130, 246, 0.3);
        border-radius: 20px;
        padding: 3rem 2rem;
        transition: all 0.3s ease;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(59, 130, 246, 0.6);
        background: rgba(59, 130, 246, 0.05);
        box-shadow: 0 0 40px rgba(59, 130, 246, 0.1);
    }
    
    [data-testid="stFileUploader"] label {
        color: #cbd5e1 !important;
    }
    
    /* Progress bars */
    .stProgress > div > div {
        background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 100%);
        border-radius: 8px;
        box-shadow: 0 0 20px rgba(59, 130, 246, 0.4);
    }
    
    .stProgress > div {
        background: rgba(15, 23, 42, 0.6);
        border-radius: 8px;
    }
    
    /* Images */
    [data-testid="stImage"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(59, 130, 246, 0.2);
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.4);
    }
    
    /* Alert messages */
    .stAlert {
        background: rgba(15, 23, 42, 0.8);
        backdrop-filter: blur(20px);
        border-radius: 12px;
        border-left-width: 3px;
        color: #e2e8f0;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(15, 23, 42, 0.6);
        backdrop-filter: blur(20px);
        border-radius: 12px;
        font-weight: 500;
        color: #cbd5e1;
        border: 1px solid rgba(59, 130, 246, 0.2);
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(59, 130, 246, 0.1);
        border-color: rgba(59, 130, 246, 0.4);
    }
    
    .streamlit-expanderContent {
        background: rgba(15, 23, 42, 0.4);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(59, 130, 246, 0.2);
        border-top: none;
        border-radius: 0 0 12px 12px;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(15, 23, 42, 0.4);
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
        border-radius: 10px;
    }
    
    /* Animated Confidence Bars */
    .confidence-bar-container {
        background: rgba(15, 23, 42, 0.6);
        border-radius: 12px;
        padding: 1rem;
        margin: 0.75rem 0;
        border: 1px solid rgba(59, 130, 246, 0.2);
        transition: all 0.3s ease;
    }
    
    .confidence-bar-container:hover {
        border-color: rgba(59, 130, 246, 0.4);
        transform: translateX(4px);
        box-shadow: 0 4px 20px rgba(59, 130, 246, 0.2);
    }
    
    .confidence-bar {
        height: 12px;
        background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 100%);
        border-radius: 6px;
        transition: width 1.5s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 0 20px rgba(59, 130, 246, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .confidence-bar::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        animation: shimmer 2s infinite;
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    .confidence-label {
        display: flex;
        justify-content: space-between;
        margin-bottom: 0.5rem;
        color: #cbd5e1;
        font-weight: 500;
    }
    
    .confidence-high {
        background: linear-gradient(90deg, #10b981 0%, #34d399 100%);
    }
    
    .confidence-medium {
        background: linear-gradient(90deg, #f59e0b 0%, #fbbf24 100%);
    }
    
    .confidence-low {
        background: linear-gradient(90deg, #ef4444 0%, #f87171 100%);
    }
    
    /* Animated Counter */
    @keyframes countUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .stat-number {
        animation: countUp 0.6s ease-out;
    }
    
    /* Page Transitions */
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .fade-in {
        animation: fadeIn 0.6s ease-out;
    }
    
    .slide-in {
        animation: slideIn 0.5s ease-out;
    }
    
    /* Pulse Animation for Icons */
    @keyframes pulse {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.05);
        }
    }
    
    .pulse-icon {
        animation: pulse 2s ease-in-out infinite;
    }
    
    /* Success Celebration Animation */
    @keyframes celebrate {
        0% {
            transform: scale(0.8) rotate(-5deg);
            opacity: 0;
        }
        50% {
            transform: scale(1.1) rotate(5deg);
        }
        100% {
            transform: scale(1) rotate(0deg);
            opacity: 1;
        }
    }
    
    .celebrate {
        animation: celebrate 0.6s cubic-bezier(0.68, -0.55, 0.265, 1.55);
    }
    
    /* Color-coded Result Badges */
    .result-badge {
        display: inline-block;
        padding: 0.5rem 1.5rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 1rem;
        animation: fadeIn 0.5s ease-out;
    }
    
    .badge-high {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(52, 211, 153, 0.2) 100%);
        border: 1px solid rgba(16, 185, 129, 0.5);
        color: #34d399;
    }
    
    .badge-medium {
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.2) 0%, rgba(251, 191, 36, 0.2) 100%);
        border: 1px solid rgba(245, 158, 11, 0.5);
        color: #fbbf24;
    }
    
    .badge-low {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.2) 0%, rgba(248, 113, 113, 0.2) 100%);
        border: 1px solid rgba(239, 68, 68, 0.5);
        color: #f87171;
    }
    
    /* Product Icons */
    .product-icon {
        font-size: 5rem;
        margin: 1rem 0;
        display: inline-block;
        animation: celebrate 0.8s cubic-bezier(0.68, -0.55, 0.265, 1.55);
    }
    
    /* Floating Animation */
    @keyframes float {
        0%, 100% {
            transform: translateY(0px);
        }
        50% {
            transform: translateY(-10px);
        }
    }
    
    .floating {
        animation: float 3s ease-in-out infinite;
    }
    
    /* Glow Effect */
    .glow {
        box-shadow: 0 0 40px rgba(59, 130, 246, 0.4);
        animation: glow-pulse 2s ease-in-out infinite;
    }
    
    @keyframes glow-pulse {
        0%, 100% {
            box-shadow: 0 0 40px rgba(59, 130, 246, 0.4);
        }
        50% {
            box-shadow: 0 0 60px rgba(59, 130, 246, 0.6);
        }
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    html {
        scroll-behavior: smooth;
    }
    
    .stCaption {
        color: #94a3b8 !important;
    }
    
    .main p, .main li, .main span {
        color: #cbd5e1;
    }
    
    .main h1, .main h2, .main h3, .main h4 {
        color: #e2e8f0;
    }
    
    .main strong {
        color: #f1f5f9;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize database
@st.cache_resource
def get_database():
    """Initialize and return database instance"""
    return Database()

# Initialize session state
def init_session_state():
    """Initialize session state variables"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'page' not in st.session_state:
        st.session_state.page = 'login'
    if 'current_tab' not in st.session_state:
        st.session_state.current_tab = 'dashboard'

@st.cache_resource
def load_model():
    """Load the trained ResNet18 model"""
    try:
        classes = ['phone', 'smart watch', 'steel watch', 'watch', 'waterbottle']
        num_classes = len(classes)
        
        model = models.resnet18(pretrained=False)
        model.fc = torch.nn.Linear(model.fc.in_features, num_classes)
        
        checkpoint = torch.load("product_resnet.pth", map_location="cpu")
        model.load_state_dict(checkpoint)
        model.eval()
        
        return model, classes
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None, None


def preprocess_image(image):
    """Preprocess the uploaded image for model prediction"""
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], 
                           [0.229, 0.224, 0.225])
    ])
    return transform(image).unsqueeze(0)


def get_product_icon(class_name):
    """Return emoji icon for product class"""
    icons = {
        'phone': '📱',
        'smart watch': '⌚',
        'steel watch': '⌚',
        'watch': '⏰',
        'waterbottle': '💧'
    }
    return icons.get(class_name, '📦')


def get_confidence_badge(confidence):
    """Return HTML badge based on confidence level"""
    if confidence >= 90:
        return '<div class="result-badge badge-high">🎯 HIGH CONFIDENCE</div>'
    elif confidence >= 70:
        return '<div class="result-badge badge-medium">⚡ MEDIUM CONFIDENCE</div>'
    else:
        return '<div class="result-badge badge-low">⚠️ LOW CONFIDENCE</div>'


def get_confidence_class(confidence):
    """Return CSS class based on confidence level"""
    if confidence >= 90:
        return 'confidence-high'
    elif confidence >= 70:
        return 'confidence-medium'
    else:
        return 'confidence-low'


def create_animated_confidence_bar(class_name, probability, index):
    """Create an animated confidence bar with color coding"""
    confidence_class = get_confidence_class(probability)
    
    return f"""
        <div class="confidence-bar-container slide-in" style="animation-delay: {index * 0.1}s;">
            <div class="confidence-label">
                <span style="font-size: 1rem;">{class_name.capitalize()}</span>
                <span style="font-weight: 700; font-family: 'JetBrains Mono', monospace;">{probability:.2f}%</span>
            </div>
            <div style="background: rgba(15, 23, 42, 0.8); border-radius: 6px; overflow: hidden;">
                <div class="confidence-bar {confidence_class}" style="width: {probability}%;"></div>
            </div>
        </div>
    """


def predict_image(model, image, classes):
    """Make prediction on the uploaded image"""
    try:
        image_tensor = preprocess_image(image)
        
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)
        
        predicted_class = classes[predicted.item()]
        confidence_score = confidence.item() * 100
        
        all_probs = {classes[i]: probabilities[0][i].item() * 100 for i in range(len(classes))}
        
        return predicted_class, confidence_score, all_probs
    except Exception as e:
        st.error(f"Error during prediction: {e}")
        return None, None, None
    """Make prediction on the uploaded image"""
    try:
        image_tensor = preprocess_image(image)
        
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)
        
        predicted_class = classes[predicted.item()]
        confidence_score = confidence.item() * 100
        
        all_probs = {classes[i]: probabilities[0][i].item() * 100 for i in range(len(classes))}
        
        return predicted_class, confidence_score, all_probs
    except Exception as e:
        st.error(f"Error during prediction: {e}")
        return None, None, None


def login_page(db):
    """Display login page"""
    st.markdown("""
        <div style="text-align:center;padding:4rem 2rem 2rem 2rem;">
            <div class="sub-header">AI-POWERED PRODUCT INTELLIGENCE</div>
            <div class="main-header">
                <span class="italic">Transforming</span>
                <span class="bold">Product Recognition</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submit = st.form_submit_button("Access Dashboard", use_container_width=True)
            
            if submit:
                if username and password:
                    success, result = db.authenticate_user(username, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.user = result
                        st.session_state.page = 'main'
                        st.session_state.current_tab = 'dashboard'
                        st.success("✓ Authentication successful!")
                        st.rerun()
                    else:
                        st.error(f"✗ {result}")
                else:
                    st.warning("⚠ Please enter both username and password")
        
        st.divider()
        st.write("**New to VisionAI Pro?**")
        st.write("Create an account to start using our AI-powered product classification.")
        if st.button("Create Account", use_container_width=True):
            st.session_state.page = 'signup'
            st.rerun()


def signup_page(db):
    """Display signup page"""
    st.markdown("""
        <div style="text-align:center;padding:4rem 2rem 2rem 2rem;">
            <div class="sub-header">JOIN THE FUTURE</div>
            <div class="main-header">
                <span class="italic">Experience</span>
                <span class="bold">Intelligence</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("signup_form"):
            username = st.text_input("Username", placeholder="Choose a username")
            email = st.text_input("Email (Optional)", placeholder="your.email@example.com")
            password = st.text_input("Password", type="password", placeholder="Create a password")
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
            submit = st.form_submit_button("Launch Account", use_container_width=True)
            
            if submit:
                if not username or not password:
                    st.warning("⚠ Username and password are required")
                elif password != confirm_password:
                    st.error("✗ Passwords do not match")
                elif len(password) < 6:
                    st.error("✗ Password must be at least 6 characters long")
                else:
                    success, message = db.create_user(username, password, email if email else None)
                    if success:
                        st.success(f"✓ {message} Please login to continue.")
                        st.balloons()
                    else:
                        st.error(f"✗ {message}")
        
        st.divider()
        st.write("**Already have an account?**")
        if st.button("Sign In", use_container_width=True):
            st.session_state.page = 'login'
            st.rerun()


def show_prediction_history(db, user_id):
    """Display user's prediction history"""
    st.subheader("📜 Your Recent Predictions")
    
    predictions = db.get_user_predictions(user_id, limit=10)
    
    if predictions:
        for pred in predictions:
            with st.expander(f"🔬 {pred['predicted_class'].capitalize()} - {pred['created_at']}", expanded=False):
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.write(f"**Predicted Class:** {pred['predicted_class'].capitalize()}")
                    st.write(f"**Confidence:** {pred['confidence_score']:.2f}%")
                    if pred['image_name']:
                        st.write(f"**Image:** {pred['image_name']}")
                
                with col2:
                    st.write("**All Probabilities:**")
                    for class_name, prob in pred['all_probabilities'].items():
                        st.write(f"• {class_name.capitalize()}: {prob:.2f}%")
    else:
        st.info("🎯 No predictions yet. Upload an image to get started!")


def show_analytics(db, user_id):
    """Display comprehensive analytics dashboard"""
    st.markdown("""
        <div style="text-align:center;padding:2rem 2rem 1rem 2rem;" class="fade-in">
            <div class="sub-header">INSIGHTS & INTELLIGENCE</div>
            <div class="main-header">
                <span class="italic">Analytics</span>
                <span class="bold">Dashboard</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    predictions = db.get_user_predictions(user_id, limit=1000)
    
    if not predictions:
        st.info("📊 No analytics available yet. Start making predictions to see your insights!")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="analytics-card slide-in" style="animation-delay: 0s;">
                <h3>📈 Total Predictions</h3>
                <div style="text-align: center;">
                    <span class="stat-number">{len(predictions)}</span>
                    <div class="stat-label">Analyses</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    avg_confidence = sum(p['confidence_score'] for p in predictions) / len(predictions)
    
    with col2:
        st.markdown(f"""
            <div class="analytics-card slide-in" style="animation-delay: 0.1s;">
                <h3>🎯 Avg Confidence</h3>
                <div style="text-align: center;">
                    <span class="stat-number">{avg_confidence:.1f}%</span>
                    <div class="stat-label">Accuracy</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    unique_classes = len(set(p['predicted_class'] for p in predictions))
    
    with col3:
        st.markdown(f"""
            <div class="analytics-card slide-in" style="animation-delay: 0.2s;">
                <h3>🏷️ Categories</h3>
                <div style="text-align: center;">
                    <span class="stat-number">{unique_classes}</span>
                    <div class="stat-label">Detected</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    most_confident = max(predictions, key=lambda x: x['confidence_score'])
    
    with col4:
        st.markdown(f"""
            <div class="analytics-card slide-in" style="animation-delay: 0.3s;">
                <h3>⭐ Best Match</h3>
                <div style="text-align: center;">
                    <span class="stat-number">{most_confident['confidence_score']:.1f}%</span>
                    <div class="stat-label">{most_confident['predicted_class'].capitalize()}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div class="analytics-card fade-in">
                <h3>📊 Classification Distribution</h3>
            </div>
        """, unsafe_allow_html=True)
        
        class_counts = Counter(p['predicted_class'] for p in predictions)
        
        # Create animated bars for distribution
        for index, (class_name, count) in enumerate(class_counts.most_common()):
            percentage = (count / len(predictions)) * 100
            icon = get_product_icon(class_name)
            
            st.markdown(f"""
                <div class="confidence-bar-container" style="animation-delay: {index * 0.1}s;">
                    <div class="confidence-label">
                        <span>{icon} {class_name.capitalize()}</span>
                        <span style="font-weight: 700; font-family: 'JetBrains Mono', monospace;">{count} ({percentage:.1f}%)</span>
                    </div>
                    <div style="background: rgba(15, 23, 42, 0.8); border-radius: 6px; overflow: hidden;">
                        <div class="confidence-bar" style="width: {percentage}%;"></div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div class="analytics-card fade-in">
                <h3>🔥 Confidence Breakdown</h3>
            </div>
        """, unsafe_allow_html=True)
        
        high_conf = sum(1 for p in predictions if p['confidence_score'] >= 90)
        medium_conf = sum(1 for p in predictions if 70 <= p['confidence_score'] < 90)
        low_conf = sum(1 for p in predictions if p['confidence_score'] < 70)
        
        total = len(predictions)
        high_pct = (high_conf / total) * 100
        medium_pct = (medium_conf / total) * 100
        low_pct = (low_conf / total) * 100
        
        st.markdown(f"""
            <div class="confidence-bar-container" style="animation-delay: 0s;">
                <div class="confidence-label">
                    <span>🎯 High Confidence (≥90%)</span>
                    <span style="font-weight: 700; font-family: 'JetBrains Mono', monospace;">{high_conf} ({high_pct:.1f}%)</span>
                </div>
                <div style="background: rgba(15, 23, 42, 0.8); border-radius: 6px; overflow: hidden;">
                    <div class="confidence-bar confidence-high" style="width: {high_pct}%;"></div>
                </div>
            </div>
            
            <div class="confidence-bar-container" style="animation-delay: 0.1s;">
                <div class="confidence-label">
                    <span>⚡ Medium Confidence (70-89%)</span>
                    <span style="font-weight: 700; font-family: 'JetBrains Mono', monospace;">{medium_conf} ({medium_pct:.1f}%)</span>
                </div>
                <div style="background: rgba(15, 23, 42, 0.8); border-radius: 6px; overflow: hidden;">
                    <div class="confidence-bar confidence-medium" style="width: {medium_pct}%;"></div>
                </div>
            </div>
            
            <div class="confidence-bar-container" style="animation-delay: 0.2s;">
                <div class="confidence-label">
                    <span>⚠️ Low Confidence (<70%)</span>
                    <span style="font-weight: 700; font-family: 'JetBrains Mono', monospace;">{low_conf} ({low_pct:.1f}%)</span>
                </div>
                <div style="background: rgba(15, 23, 42, 0.8); border-radius: 6px; overflow: hidden;">
                    <div class="confidence-bar confidence-low" style="width: {low_pct}%;"></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
        <div class="analytics-card fade-in">
            <h3>⏱️ Recent Activity (Last 5 Predictions)</h3>
        </div>
    """, unsafe_allow_html=True)
    
    for index, pred in enumerate(predictions[:5]):
        icon = get_product_icon(pred['predicted_class'])
        confidence_class = get_confidence_class(pred['confidence_score'])
        
        st.markdown(f"""
            <div class="analytics-metric slide-in" style="animation-delay: {index * 0.1}s;">
                <span class="metric-label">{icon} {pred['created_at']} - {pred['predicted_class'].capitalize()}</span>
                <span class="metric-value" style="color: {'#34d399' if pred['confidence_score'] >= 90 else '#fbbf24' if pred['confidence_score'] >= 70 else '#f87171'};">{pred['confidence_score']:.1f}%</span>
            </div>
        """, unsafe_allow_html=True)


def show_dashboard(db, user):
    """Show main dashboard with tabs/cards to navigate"""
    st.markdown("""
        <div style="text-align:center;padding:2rem 2rem 1rem 2rem;" class="fade-in">
            <div class="sub-header">AI-POWERED INTELLIGENCE</div>
            <div class="main-header">
                <span class="italic">Your</span>
                <span class="bold">Dashboard</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    stats = db.get_user_stats(user['user_id'])
    predictions = db.get_user_predictions(user['user_id'], limit=1000)
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_predictions = stats['total_predictions'] if stats else 0
    avg_confidence = sum(p['confidence_score'] for p in predictions) / len(predictions) if predictions else 0
    unique_classes = len(set(p['predicted_class'] for p in predictions)) if predictions else 0
    most_confident = max(predictions, key=lambda x: x['confidence_score']) if predictions else None
    
    with col1:
        st.markdown(f"""
            <div class="analytics-card slide-in" style="animation-delay: 0s;">
                <h3>📈 Total</h3>
                <div style="text-align: center;">
                    <span class="stat-number">{total_predictions}</span>
                    <div class="stat-label">Predictions</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="analytics-card slide-in" style="animation-delay: 0.1s;">
                <h3>🎯 Average</h3>
                <div style="text-align: center;">
                    <span class="stat-number">{avg_confidence:.1f}%</span>
                    <div class="stat-label">Confidence</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="analytics-card slide-in" style="animation-delay: 0.2s;">
                <h3>🏷️ Classes</h3>
                <div style="text-align: center;">
                    <span class="stat-number">{unique_classes}</span>
                    <div class="stat-label">Detected</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        best_score = most_confident['confidence_score'] if most_confident else 0
        best_class = most_confident['predicted_class'] if most_confident else 'N/A'
        st.markdown(f"""
            <div class="analytics-card slide-in" style="animation-delay: 0.3s;">
                <h3>⭐ Best</h3>
                <div style="text-align: center;">
                    <span class="stat-number">{best_score:.1f}%</span>
                    <div class="stat-label">{best_class.capitalize()}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    st.markdown("""
        <div style="text-align:center; margin-bottom: 2rem;" class="fade-in">
            <h2 style="color: #e2e8f0; font-weight: 600;">What would you like to do?</h2>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
            <div class="glass-card slide-in" style="text-align: center; cursor: pointer; animation-delay: 0.1s;">
                <div style="font-size: 4rem; margin-bottom: 1rem;" class="pulse-icon">🎯</div>
                <h2 style="color: #e2e8f0; margin-bottom: 1rem;">Make Prediction</h2>
                <p style="color: #94a3b8; margin-bottom: 1.5rem;">Upload an image and let AI classify your product</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Start Analysis", key="btn_prediction", use_container_width=True):
            st.session_state.current_tab = 'prediction'
            st.rerun()
    
    with col2:
        st.markdown("""
            <div class="glass-card slide-in" style="text-align: center; cursor: pointer; animation-delay: 0.2s;">
                <div style="font-size: 4rem; margin-bottom: 1rem;" class="pulse-icon">📊</div>
                <h2 style="color: #e2e8f0; margin-bottom: 1rem;">Analytics</h2>
                <p style="color: #94a3b8; margin-bottom: 1.5rem;">View detailed insights and statistics</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("View Analytics", key="btn_analytics", use_container_width=True):
            st.session_state.current_tab = 'analytics'
            st.rerun()
    
    with col3:
        st.markdown("""
            <div class="glass-card slide-in" style="text-align: center; cursor: pointer; animation-delay: 0.3s;">
                <div style="font-size: 4rem; margin-bottom: 1rem;" class="pulse-icon">📜</div>
                <h2 style="color: #e2e8f0; margin-bottom: 1rem;">History</h2>
                <p style="color: #94a3b8; margin-bottom: 1.5rem;">Review your past predictions</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("View History", key="btn_history", use_container_width=True):
            st.session_state.current_tab = 'history'
            st.rerun()


def show_prediction_page(db, user):
    """Show the prediction page with back button"""
    if st.button("← Back to Dashboard", key="back_from_prediction"):
        st.session_state.current_tab = 'dashboard'
        st.rerun()
    
    st.markdown("""
        <div style="text-align:center;padding:2rem 2rem 1rem 2rem;" class="fade-in">
            <div class="sub-header">ARTIFICIAL INTELLIGENCE</div>
            <div class="main-header">
                <span class="italic">Intelligent</span>
                <span class="bold">Product Analysis</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    model, classes = load_model()
    
    if model is None:
        st.error("⚠ Could not load the model. Please ensure 'product_resnet.pth' is in the same directory.")
        return
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="slide-in">', unsafe_allow_html=True)
        st.subheader("📤 Upload Image")
        uploaded_file = st.file_uploader(
            "Choose a product image...",
            type=["jpg", "jpeg", "png"],
            help="Upload an image of a product (phone, watch, smart watch, steel watch, or water bottle)"
        )
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file).convert("RGB")
            st.image(image, caption="✓ Image Loaded", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="slide-in" style="animation-delay: 0.2s;">', unsafe_allow_html=True)
        st.subheader("🤖 AI Analysis")
        
        if uploaded_file is not None:
            with st.spinner("🔄 Analyzing image..."):
                predicted_class, confidence_score, all_probs = predict_image(model, image, classes)
            
            if predicted_class:
                db.log_prediction(
                    user_id=user['user_id'],
                    image_name=uploaded_file.name,
                    predicted_class=predicted_class,
                    confidence_score=confidence_score,
                    all_probabilities=all_probs
                )
                
                # Get product icon
                product_icon = get_product_icon(predicted_class)
                confidence_badge = get_confidence_badge(confidence_score)
                
                st.markdown(f"""
                    <div class="prediction-box glow celebrate">
                        <div class="product-icon floating">{product_icon}</div>
                        <div class="prediction-label">AI Classification Result</div>
                        <div class="prediction-result">{predicted_class}</div>
                        <div style="font-size: 1.5rem; color: #cbd5e1; position: relative; z-index: 2; font-weight: 700; font-family: 'JetBrains Mono', monospace;">
                            {confidence_score:.2f}%
                        </div>
                        {confidence_badge}
                    </div>
                """, unsafe_allow_html=True)
                
                st.success("✓ Analysis completed and saved!")
                
                # Confetti animation for high confidence
                if confidence_score >= 90:
                    st.balloons()
                
                st.markdown("<br>", unsafe_allow_html=True)
                st.subheader("📊 Detailed Confidence Scores")
                
                # Sort probabilities
                sorted_probs = dict(sorted(all_probs.items(), key=lambda x: x[1], reverse=True))
                
                # Create animated confidence bars
                for index, (class_name, prob) in enumerate(sorted_probs.items()):
                    st.markdown(
                        create_animated_confidence_bar(class_name, prob, index),
                        unsafe_allow_html=True
                    )
        else:
            st.markdown("""
                <div style="text-align: center; padding: 3rem 1rem;">
                    <div style="font-size: 5rem; margin-bottom: 1rem;" class="pulse-icon">🎯</div>
                    <p style="color: #94a3b8; font-size: 1.1rem;">Upload an image to begin AI analysis</p>
                </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def show_analytics_page(db, user):
    """Show analytics page with back button"""
    if st.button("← Back to Dashboard", key="back_from_analytics"):
        st.session_state.current_tab = 'dashboard'
        st.rerun()
    
    show_analytics(db, user['user_id'])


def show_history_page(db, user):
    """Show history page with back button"""
    if st.button("← Back to Dashboard", key="back_from_history"):
        st.session_state.current_tab = 'dashboard'
        st.rerun()
    
    st.markdown("""
        <div style="text-align:center;padding:2rem 2rem 1rem 2rem;">
            <div class="sub-header">YOUR ANALYSIS</div>
            <div class="main-header">
                <span class="italic">Prediction</span>
                <span class="bold">History</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    show_prediction_history(db, user['user_id'])


def main_app(db, user):
    """Main application page with tab-based navigation"""
    col1, col2, col3 = st.columns([2, 3, 2])
    
    with col1:
        st.markdown(f"""
            <div style="padding: 1rem;">
                <div style="font-size: 0.875rem; color: #64748b; text-transform: uppercase; letter-spacing: 1px;">Welcome</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #e2e8f0;">👤 {user["username"]}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div style="text-align:center; padding:1rem;">
                <div style="font-size: 2rem; font-weight: 700; background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                    ⚡ VisionAI Pro
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("<div style='padding: 1.5rem 0;'></div>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.page = 'login'
            st.session_state.current_tab = 'dashboard'
            st.rerun()
    
    st.divider()
    
    if st.session_state.current_tab == 'dashboard':
        show_dashboard(db, user)
    elif st.session_state.current_tab == 'prediction':
        show_prediction_page(db, user)
    elif st.session_state.current_tab == 'analytics':
        show_analytics_page(db, user)
    elif st.session_state.current_tab == 'history':
        show_history_page(db, user)


def main():
    """Main entry point of the application"""
    init_session_state()
    db = get_database()
    
    if not st.session_state.logged_in:
        if st.session_state.page == 'signup':
            signup_page(db)
        else:
            login_page(db)
    else:
        main_app(db, st.session_state.user)


if __name__ == "__main__":
    main()