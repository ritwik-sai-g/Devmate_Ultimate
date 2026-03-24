"""
User-related database models
"""
from datetime import datetime
from . import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


class User(UserMixin, db.Model):
    """User model for authentication and profile information"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False)
    avatar = db.Column(db.String(500))
    password_hash = db.Column(db.String(255))

    # OAuth provider info
    google_id = db.Column(db.String(255), unique=True, nullable=True)
    github_id = db.Column(db.String(255), unique=True, nullable=True)

    # Profile information
    college = db.Column(db.String(255))
    year = db.Column(db.String(50))
    course = db.Column(db.String(255))
    bio = db.Column(db.Text)

    # Social links
    github_username = db.Column(db.String(255))
    linkedin_url = db.Column(db.String(500))
    avatar_url = db.Column(db.String(500))

    # Profile completion status
    profile_completed = db.Column(db.Boolean, default=False)

    # Timestamps
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)

    # Relationships
    skills = db.relationship('UserSkill', back_populates='user',
                             cascade='all, delete-orphan', lazy='dynamic')
    interests = db.relationship('Interest', back_populates='user',
                                cascade='all, delete-orphan', lazy='dynamic')
    created_projects = db.relationship('Project', back_populates='creator',
                                       foreign_keys='Project.creator_id')
    team_memberships = db.relationship('TeamMember', back_populates='user',
                                       cascade='all, delete-orphan')
    join_requests = db.relationship('JoinRequest', back_populates='user',
                                    cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.email}>'

    def to_dict(self, include_skills=True, include_interests=True):
        """Convert user object to dictionary"""
        user_dict = {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'avatar': self.avatar or self.avatar_url or self.name[0].upper(),
            'college': self.college,
            'year': self.year,
            'course': self.course,
            'bio': self.bio,
            'github_username': self.github_username,
            'linkedin_url': self.linkedin_url,
            'avatar_url': self.avatar_url,
            'profile_completed': self.profile_completed,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_skills:
            user_dict['skills'] = [us.to_dict() for us in self.skills.all()]

        if include_interests:
            user_dict['interests'] = [i.to_dict()
                                      for i in self.interests.all()]

        return user_dict

    def update_profile(self, data):
        """Update user profile with provided data"""
        allowed_fields = ['name', 'college', 'year', 'course', 'bio',
                          'github_username', 'linkedin_url', 'avatar', 'avatar_url']

        # Extract skills before processing other fields
        skills = data.pop('skills', None)

        for field in allowed_fields:
            if field in data:
                setattr(self, field, data[field])

        # Handle skills update
        if skills is not None:
            # Delete existing user_skills for this user
            UserSkill.query.filter_by(user_id=self.id).delete()

            # Create new user_skills for each skill
            for skill_name in skills:
                if not skill_name or not skill_name.strip():
                    continue

                # Check if skill exists
                skill = Skill.query.filter_by(name=skill_name).first()

                # Create skill if it doesn't exist
                if not skill:
                    skill = Skill(name=skill_name, category='general')
                    db.session.add(skill)
                    db.session.flush()  # Ensure skill gets an ID

                # Create user_skill relationship
                user_skill = UserSkill(user_id=self.id, skill_id=skill.id)
                db.session.add(user_skill)

        self.updated_at = datetime.utcnow()

        # Check if profile is completed
        required_fields = ['name', 'college', 'year', 'course']
        if all(getattr(self, field) for field in required_fields):
            self.profile_completed = True

    # Auth helpers
    def set_password(self, password: str) -> None:
        if not password:
            raise ValueError('Password required')
        # Force PBKDF2 to avoid environments lacking hashlib.scrypt
        self.password_hash = generate_password_hash(
            password, method='pbkdf2:sha256')

    def check_password(self, password: str) -> bool:
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)


class Skill(db.Model):
    """Skill model for technology skills"""
    __tablename__ = 'skills'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    # frontend, backend, mobile, ai, etc.
    category = db.Column(db.String(50), nullable=False)

    # Relationships
    user_skills = db.relationship('UserSkill', back_populates='skill')
    project_skills = db.relationship('ProjectSkill', back_populates='skill')

    def __repr__(self):
        return f'<Skill {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category
        }


class UserSkill(db.Model):
    """Many-to-many relationship between users and skills"""
    __tablename__ = 'user_skills'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey(
        'skills.id'), nullable=False)
    # beginner, intermediate, advanced
    proficiency_level = db.Column(db.String(50), default='intermediate')

    # Timestamps
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship('User', back_populates='skills')
    skill = db.relationship('Skill', back_populates='user_skills')

    # Unique constraint
    __table_args__ = (db.UniqueConstraint(
        'user_id', 'skill_id', name='unique_user_skill'),)

    def __repr__(self):
        return f'<UserSkill user_id={self.user_id} skill_id={self.skill_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'skill': self.skill.to_dict() if self.skill else None,
            'proficiency_level': self.proficiency_level,
            'added_at': self.added_at.isoformat() if self.added_at else None
        }


class Interest(db.Model):
    """User interests model"""
    __tablename__ = 'interests'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    interest_name = db.Column(db.String(100), nullable=False)

    # Relationships
    user = db.relationship('User', back_populates='interests')

    def __repr__(self):
        return f'<Interest {self.interest_name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.interest_name
        }


class EmailVerification(db.Model):
    """Email verification OTP storage for signup"""
    __tablename__ = 'email_verifications'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    otp = db.Column(db.String(6), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)

    # Store temporary signup data until verification is complete
    full_name = db.Column(db.String(255))
    password_hash = db.Column(db.String(255))
    college = db.Column(db.String(255))
    year = db.Column(db.String(50))
    course = db.Column(db.String(255))
    linkedin_url = db.Column(db.String(500))
    github_username = db.Column(db.String(255))

    # For step 2 & 3 data
    skills = db.Column(db.JSON)  # Store as JSON array
    interests = db.Column(db.JSON)  # Store as JSON array
    bio = db.Column(db.Text)

    # Timestamps
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False)
    # OTP expires after 10 minutes
    expires_at = db.Column(db.DateTime, nullable=False)
    verified_at = db.Column(db.DateTime)

    def __repr__(self):
        return f'<EmailVerification {self.email}>'

    def is_otp_expired(self):
        """Check if OTP has expired"""
        return datetime.utcnow() > self.expires_at

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
