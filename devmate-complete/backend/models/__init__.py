"""
Database models for DevMate application
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import models so they're registered with SQLAlchemy
from .user import User, Skill, UserSkill, Interest
from .project import Project, ProjectSkill, TeamMember

__all__ = ['db', 'User', 'Skill', 'UserSkill', 'Interest', 'Project', 'ProjectSkill', 'TeamMember']

