# DevMate Backend Setup Guide

## ✅ What's Been Created

All backend files have been created successfully!

- ✅ Database models (User, Project, Team, Skills)
- ✅ API routes (auth, users, projects, teams)
- ✅ Flask application structure
- ✅ Configuration files
- ✅ Requirements.txt

## 📋 Next Steps - Follow These Commands

### 1. Create MySQL Database

Open your terminal and run:

```bash
# Connect to MySQL
mysql -u root -p

# Create database
CREATE DATABASE devmate_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# Exit MySQL
exit
```

### 2. Setup Environment Variables

Create `.env` file in the backend directory:

```bash
cd "/Users/marthanda/Downloads/DEVMATE LATEST/devmate-complete/backend"
nano .env
```

**Copy and paste this content (modify with your MySQL password):**

```env
# Database Configuration - CHANGE YOUR PASSWORD HERE
DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost/devmate_db

# Flask Configuration
SECRET_KEY=your-secret-key-change-this-in-production-abc123xyz
FLASK_ENV=development
FLASK_DEBUG=True

# Google OAuth (Get from Google Cloud Console)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:5000/api/auth/callback/google

# GitHub OAuth (Get from GitHub Developer Settings)
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
GITHUB_REDIRECT_URI=http://localhost:5000/api/auth/callback/github

# Frontend URL
FRONTEND_URL=http://file:///Users/marthanda/Downloads/DEVMATE%20LATEST/devmate-complete
```

### 3. Initialize Database

Run these commands in your terminal (make sure venv is activated):

```bash
# Make sure you're in the backend directory
cd "/Users/marthanda/Downloads/DEVMATE LATEST/devmate-complete/backend"

# Activate virtual environment
source venv/bin/activate

# Initialize Flask-Migrate
flask db init

# Create initial migration
flask db migrate -m "Initial migration"

# Apply migration to database
flask db upgrade
```

### 4. Seed Initial Data (Optional)

Create a seed script to add colleges and skills:

```bash
# Create seed_data.py
cat > seed_data.py << 'EOF'
from app import create_app
from models import db
from models.user import Skill

app = create_app()
with app.app_context():
    # Add Indian colleges as skills
    colleges = [
        'IIT Madras', 'NIT Trichy', 'Anna University', 
        'VIT', 'SRM', 'Sathyabama'
    ]
    
    # Add skills
    skills = [
        {'name': 'Python', 'category': 'backend'},
        {'name': 'JavaScript', 'category': 'frontend'},
        {'name': 'Flask', 'category': 'backend'},
        {'name': 'React', 'category': 'frontend'},
        {'name': 'Node.js', 'category': 'backend'},
        {'name': 'Flutter', 'category': 'mobile'},
        {'name': 'Machine Learning', 'category': 'ai'},
        {'name': 'Deep Learning', 'category': 'ai'},
    ]
    
    for skill_data in skills:
        skill = Skill.query.filter_by(name=skill_data['name']).first()
        if not skill:
            skill = Skill(**skill_data)
            db.session.add(skill)
    
    db.session.commit()
    print("✅ Initial data seeded successfully!")
EOF

python seed_data.py
```

### 5. Start the Flask Server

```bash
# Make sure venv is activated
source venv/bin/activate

# Run Flask app
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
```

### 6. Test the API

Open a new terminal window and test:

```bash
# Health check
curl http://localhost:5000/api/health
```

You should get:
```json
{
  "status": "healthy",
  "message": "DevMate API is running",
  "version": "1.0.0"
}
```

## 🎯 Summary

### Backend Status:
- ✅ All files created
- ⏳ Database setup needed
- ⏳ Environment variables needed
- ⏳ OAuth credentials needed

### Next:
1. Run MySQL commands to create database
2. Create `.env` file with your MySQL password
3. Initialize and migrate database
4. Start Flask server
5. OAuth setup (optional for now)

## 📝 Getting OAuth Credentials (Optional - For Later)

### Google OAuth:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project → Enable Google+ API
3. Create OAuth 2.0 credentials
4. Add authorized redirect URI: `http://localhost:5000/api/auth/callback/google`

### GitHub OAuth:
1. Go to GitHub Settings → Developer settings
2. Create OAuth App
3. Add callback URL: `http://localhost:5000/api/auth/callback/github`

## 🚀 You're Almost Done!

After completing these steps, your backend will be fully functional! 

**Questions?** Let me know if you encounter any issues!

