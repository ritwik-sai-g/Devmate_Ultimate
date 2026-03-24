# DevMate Backend - Mac M2 Quick Start Guide

## 🚀 Quick Start (Mac M2)

### 1. Create MySQL Database

Open Terminal and run:

```bash
mysql -u root -p
```

Then run this SQL command (replace `password` with your MySQL root password if you have one):

```sql
CREATE DATABASE devmate_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit
```

**If you don't have a password**, use:

```bash
mysql -u root
```

### 2. Run Setup Script

```bash
cd "/Users/marthanda/Downloads/DEVMATE LATEST/devmate-complete/backend"

# If venv is not activated
source venv/bin/activate

# Run the setup script
./run.sh
```

**That's it!** The script will:
- ✅ Create `.env` file
- ✅ Setup database tables
- ✅ Seed initial data
- ✅ Start Flask server

Server will run at: **http://localhost:5000**

---

## 📝 Manual Setup (If Script Doesn't Work)

### Step 1: Create Database

```bash
mysql -u root
CREATE DATABASE devmate_db;
exit
```

### Step 2: Create .env File

```bash
nano .env
```

Paste this content:

```env
DATABASE_URL=mysql+pymysql://root:@localhost/devmate_db
SECRET_KEY=dev-secret-key-abc123
FLASK_ENV=development
FLASK_DEBUG=True
GOOGLE_CLIENT_ID=demo
GOOGLE_CLIENT_SECRET=demo
GOOGLE_REDIRECT_URI=http://localhost:5000/api/auth/callback/google
GITHUB_CLIENT_ID=demo
GITHUB_CLIENT_SECRET=demo
GITHUB_REDIRECT_URI=http://localhost:5000/api/auth/callback/github
FRONTEND_URL=http://localhost:3000
```

Press `Ctrl+X`, then `Y`, then `Enter` to save.

### Step 3: Setup Database

```bash
source venv/bin/activate
python setup_database.py
```

### Step 4: Start Server

```bash
python app.py
```

---

## 🔍 Test the API

Open a new terminal and run:

```bash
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

---

## 🛠️ Troubleshooting

### MySQL Connection Error

If you get "Access denied" error:

```bash
# Try without password
DATABASE_URL=mysql+pymysql://root@localhost/devmate_db
```

### Port Already in Use

If port 5000 is busy, change it in `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Use 5001 instead
```

### Module Not Found

Make sure venv is activated:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

---

## 📁 Project Structure

```
backend/
├── app.py                    # Main Flask application
├── config.py                 # Configuration
├── requirements.txt          # Python dependencies
├── setup_database.py        # Database setup script
├── run.sh                    # Quick start script
├── .env                      # Environment variables (create this)
├── models/                   # Database models
│   ├── user.py              # User, Skill models
│   └── project.py            # Project, Team models
├── routes/                    # API routes
│   ├── auth.py              # Authentication
│   ├── users.py              # User endpoints
│   ├── projects.py           # Project endpoints
│   └── teams.py              # Team endpoints
└── utils/                     # Helper functions
```

---

## 🎯 API Endpoints

- `GET /api/health` - Health check
- `GET /api/users` - Get all users
- `GET /api/projects` - Get all projects
- `POST /api/projects` - Create project
- `GET /api/teams/my-teams` - Get user's teams
- `GET /api/auth/google` - Google OAuth login
- `GET /api/auth/github` - GitHub OAuth login

---

## 📞 Need Help?

Check `SETUP_GUIDE.md` for detailed instructions.

