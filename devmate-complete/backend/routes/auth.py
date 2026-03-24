"""
Authentication routes for DevMate
"""
from flask import Blueprint, redirect, url_for, request, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from models.user import User, EmailVerification
from models import db
from config import Config
from datetime import datetime, timedelta
import random
import string

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


def generate_otp(length=6):
    """Generate a random OTP of specified length"""
    return ''.join(random.choices(string.digits, k=length))


def send_otp_email(email, otp):
    """Send OTP via email"""
    try:
        # DEVELOPMENT MODE: Always print OTP to console for testing
        print(f"\n{'='*60}")
        print(f"[OTP VERIFICATION]")
        print(f"Email: {email}")
        print(f"OTP: {otp}")
        print(f"{'='*60}\n")
        return True
        
        # Production: Uncomment below and remove the above print statement
        # if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
        #     print(f"[DEV MODE] OTP for {email}: {otp}")
        #     return True
        #
        # from flask_mail import Message
        # from flask import current_app
        #
        # msg = Message(
        #     subject='DevMate Email Verification',
        #     recipients=[email],
        #     html=f"""..."""
        # )
        # current_app.mail.send(msg)
        # return True
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return True


@auth_bp.route('/google', methods=['GET'])
def google_login():
    """Initiate Google OAuth login"""
    # This will redirect to Google OAuth
    # In production, use proper OAuth library
    google_auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?client_id={Config.GOOGLE_CLIENT_ID}&redirect_uri={Config.GOOGLE_REDIRECT_URI}&response_type=code&scope=openid profile email"
    return redirect(google_auth_url)


@auth_bp.route('/github', methods=['GET'])
def github_login():
    """Initiate GitHub OAuth login"""
    # This will redirect to GitHub OAuth
    github_auth_url = f"https://github.com/login/oauth/authorize?client_id={Config.GITHUB_CLIENT_ID}&redirect_uri={Config.GITHUB_REDIRECT_URI}&scope=user:email"
    return redirect(github_auth_url)


@auth_bp.route('/callback/google', methods=['GET'])
def google_callback():
    """Handle Google OAuth callback"""
    code = request.args.get('code')

    if not code:
        return jsonify({'error': 'Authorization code not found'}), 400

    # TODO: Exchange code for access token
    # For now, create a demo user
    user = User.query.filter_by(email='demo@example.com').first()

    if not user:
        user = User(
            email='demo@example.com',
            name='Demo User',
            google_id='demo_google_id'
        )
        db.session.add(user)
        db.session.commit()

    login_user(user, remember=True)
    return redirect(f'{Config.FRONTEND_URL}/pages/dashboard.html')


@auth_bp.route('/callback/github', methods=['GET'])
def github_callback():
    """Handle GitHub OAuth callback"""
    code = request.args.get('code')

    if not code:
        return jsonify({'error': 'Authorization code not found'}), 400

    # TODO: Exchange code for access token
    # For now, create a demo user
    user = User.query.filter_by(email='demo@example.com').first()

    if not user:
        user = User(
            email='demo@example.com',
            name='Demo User',
            github_id='demo_github_id'
        )
        db.session.add(user)
        db.session.commit()

    login_user(user, remember=True)
    return redirect(f'{Config.FRONTEND_URL}/pages/dashboard.html')


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """Logout current user"""
    logout_user()
    return jsonify({'message': 'Successfully logged out'}), 200


@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current authenticated user"""
    if current_user.is_authenticated:
        return jsonify(current_user.to_dict()), 200
    return jsonify({'error': 'Authentication required', 'authenticated': False}), 401


@auth_bp.route('/mock-login', methods=['POST'])
def mock_login():
    """Mock login endpoint for development without OAuth"""
    # Find or create demo user
    user = User.query.filter_by(email='demo@example.com').first()
    if not user:
        user = User(
            email='demo@example.com',
            name='Demo User',
            google_id='demo_google_id'
        )
        db.session.add(user)
        db.session.commit()

    login_user(user, remember=True)
    return jsonify(user.to_dict()), 200


# ============ NEW OTP VERIFICATION ENDPOINTS ============

@auth_bp.route('/register/send-otp', methods=['POST'])
def send_otp():
    """
    Step 1: Send OTP to email for verification
    Request body: { "email": "user@example.com" }
    """
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()

        if not email:
            return jsonify({'error': 'Email is required'}), 400

        # Check if email already registered
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 409

        # Generate OTP
        otp = generate_otp(Config.OTP_LENGTH)

        # Delete any existing verification for this email
        EmailVerification.query.filter_by(email=email).delete()
        db.session.commit()

        # Create new verification record
        expires_at = datetime.utcnow() + timedelta(minutes=Config.OTP_EXPIRY_MINUTES)
        verification = EmailVerification(
            email=email,
            otp=otp,
            expires_at=expires_at
        )
        db.session.add(verification)
        db.session.commit()

        # Send OTP via email
        send_otp_email(email, otp)

        return jsonify({
            'message': 'OTP sent successfully',
            'email': email,
            'expires_in_minutes': Config.OTP_EXPIRY_MINUTES
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/register/verify-otp', methods=['POST'])
def verify_otp():
    """
    Step 1b: Verify OTP and save step 1 data temporarily
    Request body: {
        "email": "user@example.com",
        "otp": "123456",
        "fullName": "John Doe",
        "password": "password123",
        "college": "SRM",
        "year": "3",
        "course": "cse",
        "linkedin": "https://linkedin.com/in/johndoe",
        "github": "https://github.com/johndoe"
    }
    """
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        otp = (data.get('otp') or '').strip()
        full_name = (data.get('fullName') or '').strip()
        password = data.get('password')

        if not email or not otp:
            return jsonify({'error': 'Email and OTP are required'}), 400

        # Find verification record
        verification = EmailVerification.query.filter_by(email=email).first()
        if not verification:
            return jsonify({'error': 'OTP not found. Please request a new one'}), 400

        # Check if OTP is expired
        if verification.is_otp_expired():
            return jsonify({'error': 'OTP has expired. Please request a new one'}), 400

        # Check if OTP matches
        if verification.otp != otp:
            return jsonify({'error': 'Invalid OTP'}), 400

        # Validate password
        if not password or len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400

        # Validate required fields
        if not full_name:
            return jsonify({'error': 'Full name is required'}), 400

        # Mark as verified and store step 1 data
        verification.is_verified = True
        verification.verified_at = datetime.utcnow()
        verification.full_name = full_name
        verification.password_hash = User(
            # Hash password
            email=email, name=full_name).set_password(password)
        # Store password properly
        from werkzeug.security import generate_password_hash
        verification.password_hash = generate_password_hash(
            password, method='pbkdf2:sha256')
        verification.college = data.get('college')
        verification.year = data.get('year')
        verification.course = data.get('course')
        verification.linkedin_url = data.get('linkedin')
        verification.github_username = data.get('github')

        db.session.commit()

        return jsonify({
            'message': 'Email verified successfully',
            'email': email,
            'verified': True
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/register/save-step-2', methods=['POST'])
def save_step_2():
    """
    Step 2: Save skills data temporarily
    Request body: {
        "email": "user@example.com",
        "skills": ["python", "javascript", "react"]
    }
    """
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        skills = data.get('skills', [])

        if not email:
            return jsonify({'error': 'Email is required'}), 400

        # Find verification record
        verification = EmailVerification.query.filter_by(email=email).first()
        if not verification or not verification.is_verified:
            return jsonify({'error': 'Email not verified. Please verify email first'}), 400

        # Save skills
        verification.skills = skills
        db.session.commit()

        return jsonify({
            'message': 'Skills saved successfully',
            'email': email
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/register/complete', methods=['POST'])
def complete_registration():
    """
    Step 3: Complete registration by saving all data to database
    Request body: {
        "email": "user@example.com",
        "interests": ["hackathons", "startup"],
        "bio": "Passionate developer..."
    }
    """
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        interests = data.get('interests', [])
        bio = data.get('bio', '')

        if not email:
            return jsonify({'error': 'Email is required'}), 400

        # Find verification record
        verification = EmailVerification.query.filter_by(email=email).first()
        if not verification or not verification.is_verified:
            return jsonify({'error': 'Email not verified. Please verify email first'}), 400

        # Check if email already registered (double check)
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 409

        # Create user from verification data
        user = User(
            email=email,
            name=verification.full_name,
            password_hash=verification.password_hash,
            college=verification.college,
            year=verification.year,
            course=verification.course,
            linkedin_url=verification.linkedin_url,
            github_username=verification.github_username,
            bio=bio,
            profile_completed=True
        )

        db.session.add(user)
        db.session.flush()  # Flush to get user ID

        # Add skills
        if verification.skills:
            from models.user import Skill, UserSkill
            for skill_name in verification.skills:
                if not skill_name or not skill_name.strip():
                    continue

                skill = Skill.query.filter_by(name=skill_name).first()
                if not skill:
                    skill = Skill(name=skill_name, category='general')
                    db.session.add(skill)
                    db.session.flush()

                user_skill = UserSkill(user_id=user.id, skill_id=skill.id)
                db.session.add(user_skill)

        # Add interests
        if interests:
            from models.user import Interest
            for interest_name in interests:
                if not interest_name or not interest_name.strip():
                    continue

                interest = Interest(
                    user_id=user.id,
                    interest_name=interest_name
                )
                db.session.add(interest)

        db.session.commit()

        # Delete verification record
        db.session.delete(verification)
        db.session.commit()

        # Login user
        login_user(user, remember=True)

        return jsonify({
            'message': 'Registration completed successfully',
            'user': user.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user with email/password (Old endpoint - kept for backward compatibility)."""
    data = request.get_json() or {}
    email = (data.get('email') or '').strip().lower()
    name = (data.get('name') or '').strip()
    password = data.get('password')

    if not email or not name or not password:
        return jsonify({'error': 'name, email and password are required'}), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        return jsonify({'error': 'Email already registered'}), 409

    user = User(email=email, name=name)
    try:
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user, remember=True)
        return jsonify(user.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@auth_bp.route('/login', methods=['POST'])
def password_login():
    """Login with email/password."""
    try:
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''

        if not email or not password:
            return jsonify({'error': 'email and password are required'}), 400

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            return jsonify({'error': 'Invalid credentials'}), 401

        login_user(user, remember=True)
        return jsonify(user.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
