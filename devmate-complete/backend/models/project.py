"""
Project-related database models
"""
from datetime import datetime
from . import db


class Project(db.Model):
    """Project model for collaboration projects"""
    __tablename__ = 'projects'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    # Project status
    status = db.Column(db.String(50), default='open')  # open, in-progress, completed
    
    # Project requirements
    members_needed = db.Column(db.Integer, default=3)
    college_preference = db.Column(db.String(255))  # Preferred college or 'any'
    
    # Creator
    creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, 
                          onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    creator = db.relationship('User', back_populates='created_projects', 
                             foreign_keys=[creator_id])
    team_members = db.relationship('TeamMember', back_populates='project', 
                                  cascade='all, delete-orphan', lazy='dynamic')
    required_skills = db.relationship('ProjectSkill', back_populates='project', 
                                     cascade='all, delete-orphan', lazy='dynamic')
    join_requests = db.relationship('JoinRequest', back_populates='project', 
                                   cascade='all, delete-orphan', lazy='dynamic')
    
    def __repr__(self):
        return f'<Project {self.title}>'
    
    def to_dict(self, include_members=True, include_skills=True):
        """Convert project object to dictionary"""
        project_dict = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'members_needed': self.members_needed,
            'college_preference': self.college_preference,
            'creator': {
                'id': self.creator.id,
                'name': self.creator.name,
                'avatar': self.creator.avatar or self.creator.name[0].upper()
            } if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_members:
            members = self.team_members.all()
            project_dict['team_members'] = [m.to_dict() for m in members]
            project_dict['current_members'] = len(members)
        
        if include_skills:
            project_dict['required_skills'] = [ps.to_dict() for ps in self.required_skills.all()]
        
        return project_dict
    
    def add_member(self, user, role='member'):
        """Add a team member to the project"""
        existing_member = self.team_members.filter_by(user_id=user.id).first()
        if existing_member:
            return False, "User is already a team member"
        
        team_member = TeamMember(project_id=self.id, user_id=user.id, role=role)
        db.session.add(team_member)
        
        # Update project status if enough members
        if self.team_members.count() >= self.members_needed and self.status == 'open':
            self.status = 'in-progress'
        
        return True, "Member added successfully"
    
    def remove_member(self, user_id):
        """Remove a team member from the project"""
        team_member = self.team_members.filter_by(user_id=user_id).first()
        if not team_member:
            return False, "User is not a team member"
        
        db.session.delete(team_member)
        
        # Update project status if not enough members
        if self.team_members.count() < self.members_needed:
            self.status = 'open'
        
        return True, "Member removed successfully"


class ProjectSkill(db.Model):
    """Many-to-many relationship between projects and required skills"""
    __tablename__ = 'project_skills'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'), nullable=False)
    
    # Relationships
    project = db.relationship('Project', back_populates='required_skills')
    skill = db.relationship('Skill', back_populates='project_skills')
    
    # Unique constraint
    __table_args__ = (db.UniqueConstraint('project_id', 'skill_id', name='unique_project_skill'),)
    
    def __repr__(self):
        return f'<ProjectSkill project_id={self.project_id} skill_id={self.skill_id}>'
    
    def to_dict(self):
        return self.skill.to_dict() if self.skill else None


class TeamMember(db.Model):
    """Team membership model - tracks which users are in which project teams"""
    __tablename__ = 'team_members'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    role = db.Column(db.String(100), default='member')  # member, lead, contributor, etc.
    
    # Timestamps
    joined_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    project = db.relationship('Project', back_populates='team_members')
    user = db.relationship('User', back_populates='team_memberships')
    
    # Unique constraint - user can only be in a project once
    __table_args__ = (db.UniqueConstraint('project_id', 'user_id', name='unique_project_member'),)
    
    def __repr__(self):
        return f'<TeamMember project_id={self.project_id} user_id={self.user_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user': {
                'id': self.user.id,
                'name': self.user.name,
                'email': self.user.email,
                'avatar': self.user.avatar or self.user.name[0].upper(),
                'college': self.user.college
            } if self.user else None,
            'role': self.role,
            'joined_at': self.joined_at.isoformat() if self.joined_at else None
        }


class JoinRequest(db.Model):
    """Join request model - tracks users requesting to join projects"""
    __tablename__ = 'join_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(50), default='pending')  # pending, accepted, rejected
    message = db.Column(db.Text)  # Optional message from requester
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, 
                          onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    project = db.relationship('Project', back_populates='join_requests')
    user = db.relationship('User', back_populates='join_requests')
    
    # Unique constraint - one pending request per user per project
    __table_args__ = (db.UniqueConstraint('project_id', 'user_id', 'status', name='unique_pending_request'),)
    
    def __repr__(self):
        return f'<JoinRequest project_id={self.project_id} user_id={self.user_id} status={self.status}>'
    
    def to_dict(self, include_user=True, include_project=False):
        """Convert join request to dictionary"""
        request_dict = {
            'id': self.id,
            'project_id': self.project_id,
            'user_id': self.user_id,
            'status': self.status,
            'message': self.message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_user and self.user:
            request_dict['user'] = self.user.to_dict()
        
        if include_project and self.project:
            request_dict['project'] = {
                'id': self.project.id,
                'title': self.project.title
            }
        
        return request_dict

