from flask import Flask, redirect, url_for, request, flash, render_template, session, jsonify
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Text, DateTime
from datetime import datetime
import pickle
import nltk
import os

app = Flask(__name__)
bootstrap = Bootstrap5(app)

# SQLite Database Configuration
app.config['SECRET_KEY'] = 'herzian123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///spam_filter.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Database initialization

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app)

# Load spam detection model and vectorizer
try:
    model = pickle.load(open("spam_classifier_model.pkl", "rb"))
    vectorizer = pickle.load(open("vectorizer.pkl", "rb"))
    print("Model and vectorizer loaded successfully!")
except Exception as e:
    print(f"Error loading model/vectorizer: {e}")
    model = None
    vectorizer = None

# User model removed - no authentication required

class SpamHistory(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, unique=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    prediction: Mapped[str] = mapped_column(String(20), nullable=False)  # 'spam' or 'not_spam'
    confidence: Mapped[str] = mapped_column(String(10), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

# No user authentication required

def preprocess_text(text):
    """Preprocess text for spam detection"""
    try:
        # Download NLTK data if not already present
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        
        from nltk.corpus import stopwords
        from nltk.stem import WordNetLemmatizer
        
        stop_words = set(stopwords.words('english'))
        lemmatizer = WordNetLemmatizer()

        text = text.lower()
        tokens = nltk.word_tokenize(text)
        tokens = [word for word in tokens if word.isalpha() and word not in stop_words]
        tokens = [lemmatizer.lemmatize(word) for word in tokens]
        return " ".join(tokens)
    except Exception as e:
        print(f"Error in preprocessing: {e}")
        return text.lower()

def predict_spam(message):
    """Predict if a message is spam or not"""
    if not model or not vectorizer:
        return "Error: Model not loaded", "N/A"
    
    try:
        processed = preprocess_text(message)
        vect_text = vectorizer.transform([processed])
        prediction = model.predict(vect_text)[0]
        
        # Get prediction probability for confidence
        try:
            proba = model.predict_proba(vect_text)[0]
            confidence = f"{max(proba):.2%}"
        except:
            confidence = "N/A"
        
        result = "spam" if prediction == 1 else "not_spam"
        return result, confidence
    except Exception as e:
        print(f"Error in prediction: {e}")
        return "Error", "N/A"

# JSON API Endpoints
@app.route('/api/health', methods=['GET'])
def api_health():
    """Simple health check endpoint - no authentication required"""
    return jsonify({
        "status": "healthy",
        "message": "Spam Filter API is running",
        "timestamp": datetime.utcnow().isoformat()
    })

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for spam prediction - returns JSON"""
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                "error": "Missing 'message' field in request body",
                "success": False
            }), 400
        
        message = data['message'].strip()
        
        if not message:
            return jsonify({
                "error": "Message cannot be empty",
                "success": False
            }), 400
        
        # Make prediction
        prediction, confidence = predict_spam(message)
        
        if prediction == "Error":
            return jsonify({
                "error": "Prediction failed",
                "success": False
            }), 500
        
        # Return JSON response
        is_spam = prediction == "spam"
        return jsonify({
            "success": True,
            "message": message,
            "prediction": prediction,
            "is_spam": is_spam,
            "confidence": confidence,
            "result_text": "🚫 Spam" if is_spam else "✅ Not Spam",
            "timestamp": datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Internal server error: {str(e)}",
            "success": False
        }), 500

# API login removed - no authentication required

@app.route('/api/history', methods=['GET'])
def api_history():
    """API endpoint to get spam detection history - returns JSON"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        history_entries = SpamHistory.query.order_by(
            SpamHistory.timestamp.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            "success": True,
            "data": [{
                "id": entry.id,
                "message": entry.message,
                "prediction": entry.prediction,
                "confidence": entry.confidence,
                "timestamp": entry.timestamp.isoformat(),
                "is_spam": entry.prediction == "spam"
            } for entry in history_entries.items],
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": history_entries.total,
                "pages": history_entries.pages
            }
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Failed to retrieve history: {str(e)}",
            "success": False
        }), 500

# Web Routes
# Login, registration, and logout routes removed - no authentication required

@app.route('/')
def index():
    """Main page showing recent spam detection history"""
    recent_history = SpamHistory.query.order_by(SpamHistory.timestamp.desc()).limit(10).all()
    total_messages = SpamHistory.query.count()
    spam_count = SpamHistory.query.filter_by(prediction='spam').count()
    return render_template('index.html', 
                         history=recent_history, 
                         total_messages=total_messages,
                         spam_count=spam_count)

@app.route('/predict', methods=['POST'])
def predict():
    """Handle spam prediction for new messages"""
    if request.method == 'POST':
        message = request.form.get('message', '').strip()
        
        if not message:
            flash('Please enter a message to analyze.', 'warning')
            return redirect(url_for('index'))
        
        # Make prediction
        prediction, confidence = predict_spam(message)
        
        if prediction == "Error":
            flash('Error occurred during prediction. Please try again.', 'error')
            return redirect(url_for('index'))
        
        # Save to database
        history_entry = SpamHistory(
            message=message,
            prediction=prediction,
            confidence=confidence
        )
        db.session.add(history_entry)
        db.session.commit()
        
        result_text = "🚫 Spam" if prediction == "spam" else "✅ Not Spam"
        flash(f'Prediction: {result_text} (Confidence: {confidence})', 'success')
        
    return redirect(url_for('index'))

@app.route('/history')
def history():
    """Show full message history"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    history_entries = SpamHistory.query.order_by(SpamHistory.timestamp.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('history.html', history=history_entries)

@app.route('/clear_history')
def clear_history():
    """Clear all message history"""
    SpamHistory.query.delete()
    db.session.commit()
    flash('Message history cleared successfully!', 'info')
    return redirect(url_for('index'))

@app.route('/delete_message/<int:id>')
def delete_message(id):
    """Delete a specific message from history"""
    message = SpamHistory.query.filter_by(id=id).first_or_404()
    db.session.delete(message)
    db.session.commit()
    flash('Message deleted successfully!', 'info')
    return redirect(url_for('history'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
    app.run(debug=True) 