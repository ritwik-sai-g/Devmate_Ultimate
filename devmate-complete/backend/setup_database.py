"""
Database setup script for DevMate
Run this to initialize and seed the database
"""
from app import create_app
from models import db
from models.user import Skill
from models.user import User

app = create_app()

def seed_initial_data():
    """Seed database with initial data"""
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database tables created!")
        
        # Add skills
        skills = [
            {'name': 'Python', 'category': 'backend'},
            {'name': 'JavaScript', 'category': 'frontend'},
            {'name': 'React', 'category': 'frontend'},
            {'name': 'Flask', 'category': 'backend'},
            {'name': 'Node.js', 'category': 'backend'},
            {'name': 'Flutter', 'category': 'mobile'},
            {'name': 'Machine Learning', 'category': 'ai'},
            {'name': 'Deep Learning', 'category': 'ai'},
            {'name': 'SQL', 'category': 'database'},
            {'name': 'MongoDB', 'category': 'database'},
            {'name': 'Express.js', 'category': 'backend'},
            {'name': 'Vue.js', 'category': 'frontend'},
            {'name': 'Angular', 'category': 'frontend'},
            {'name': 'Docker', 'category': 'devops'},
            {'name': 'AWS', 'category': 'devops'},
            {'name': 'UI/UX Design', 'category': 'design'},
            {'name': 'iOS Development', 'category': 'mobile'},
            {'name': 'Android Development', 'category': 'mobile'},
            {'name': 'C++', 'category': 'programming'},
            {'name': 'Java', 'category': 'programming'},
        ]
        
        for skill_data in skills:
            skill = Skill.query.filter_by(name=skill_data['name']).first()
            if not skill:
                skill = Skill(**skill_data)
                db.session.add(skill)
                print(f"  ✓ Added skill: {skill_data['name']}")
        
        db.session.commit()
        print("\n✅ Initial data seeded successfully!")
        print(f"   Total skills added: {len(skills)}")

if __name__ == '__main__':
    try:
        seed_initial_data()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

