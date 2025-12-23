# Spam Filter Flask Application

A simple Flask web application for detecting spam messages using machine learning. This app uses a pre-trained model to classify messages as spam or not spam and stores all analysis history in a SQLite database.

## Features

- 📧 Real-time spam detection using machine learning
- 🗄️ SQLite database for storing message history
- 📊 Statistics dashboard showing analysis metrics
- 📋 Full message history with pagination
- 🎨 Bootstrap-based responsive UI
- 🔍 Confidence scores for predictions

## Requirements

- Python 3.8+
- Flask and related dependencies (see requirements.txt)
- Pre-trained spam classifier model and vectorizer files

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure you have the following files in your project directory:
   - `spam_classifier_model.pkl` - Pre-trained spam classification model
   - `vectorizer.pkl` - TF-IDF vectorizer for text preprocessing

## Running the Application

1. Start the Flask development server:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

## Usage

1. **Analyze Messages**: Enter any text message in the main form and click "Analyze Message"
2. **View History**: Click "History" in the navigation to see all analyzed messages
3. **View Statistics**: The homepage shows summary statistics of all analyzed messages
4. **Delete Messages**: Remove individual messages from the history page
5. **Clear History**: Remove all messages from the database

## Database

The application uses SQLite database (`spam_filter.db`) which will be automatically created when you first run the app. The database stores:

- Message text
- Prediction result (spam/not spam)
- Confidence score
- Timestamp

## Files Structure

```
spam-filter-app/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── README.md                      # This file
├── spam_classifier_model.pkl      # Pre-trained ML model
├── vectorizer.pkl                 # Text vectorizer
├── spam_ham_dataset.csv          # Original training dataset
├── spam_detection_app.py         # Original Streamlit version
└── templates/                     # HTML templates
    ├── base.html                  # Base template with Bootstrap
    ├── index.html                 # Main page
    └── history.html               # History page
```

## Technology Stack

- **Backend**: Flask, SQLAlchemy
- **Frontend**: Bootstrap 5, HTML/CSS/JavaScript
- **Database**: SQLite
- **ML**: scikit-learn, NLTK
- **Text Processing**: TF-IDF Vectorization, NLTK preprocessing

## Notes

- The application automatically downloads required NLTK data on first run
- Message history is persistent and stored locally in SQLite database
- The app includes error handling for missing model files
- All predictions include confidence scores when available 