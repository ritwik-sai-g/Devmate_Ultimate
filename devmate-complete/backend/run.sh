#!/bin/bash

echo "🚀 DevMate Backend Setup for Mac M2"
echo "===================================="
echo ""

# Check if venv is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Virtual environment not activated!"
    echo "Activating venv..."
    source venv/bin/activate
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo ""
    echo "Creating .env file..."
    cat > .env << 'EOF'
# Database Configuration
DATABASE_URL=mysql+pymysql://root:@localhost/devmate_db

# Flask Configuration
SECRET_KEY=dev-secret-key-abc123xyz
FLASK_ENV=development
FLASK_DEBUG=True

# OAuth Configuration (Demo - replace with real credentials later)
GOOGLE_CLIENT_ID=demo
GOOGLE_CLIENT_SECRET=demo
GOOGLE_REDIRECT_URI=http://localhost:5000/api/auth/callback/google

GITHUB_CLIENT_ID=demo
GITHUB_CLIENT_SECRET=demo
GITHUB_REDIRECT_URI=http://localhost:5000/api/auth/callback/github

# Frontend URL
FRONTEND_URL=http://localhost:3000
EOF
    echo "✅ .env file created!"
    echo ""
fi

echo "📦 Setting up database..."
python setup_database.py

echo ""
echo "✅ Setup complete!"
echo ""
echo "Starting Flask server..."
echo "Backend will run at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py

