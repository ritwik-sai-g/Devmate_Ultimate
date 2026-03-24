"""
Create test data for DevMate
Run this to populate the database with sample users and projects
"""
from app import create_app
from models import db
from models.user import User, Skill, UserSkill, Interest
from models.project import Project, ProjectSkill, TeamMember

app = create_app()

def create_test_data():
    """Create sample data for testing"""
    with app.app_context():
        print("🚀 Creating test data for DevMate...")
        
        # Check if users already exist
        if User.query.count() > 0:
            print("⚠️  Database already has data. Skipping...")
            return
        
        # Create skills
        skills_data = [
            {'name': 'Python', 'category': 'backend'},
            {'name': 'JavaScript', 'category': 'frontend'},
            {'name': 'React', 'category': 'frontend'},
            {'name': 'Flask', 'category': 'backend'},
            {'name': 'Node.js', 'category': 'backend'},
            {'name': 'Flutter', 'category': 'mobile'},
            {'name': 'Machine Learning', 'category': 'ai'},
            {'name': 'Deep Learning', 'category': 'ai'},
        ]
        
        skill_map = {}
        for skill_data in skills_data:
            skill = Skill.query.filter_by(name=skill_data['name']).first()
            if not skill:
                skill = Skill(**skill_data)
                db.session.add(skill)
            skill_map[skill_data['name']] = skill
        
        db.session.commit()
        print("✅ Skills created")
        
        # Create sample users
        users_data = [
            {
                'name': 'Marthanda',
                'email': 'marthanda@srm.edu.in',
                'college': 'SRM Institute',
                'year': '3rd Year',
                'course': 'B.Tech CSE',
                'bio': 'Passionate about web development and machine learning',
                'github_username': 'marthanda',
                'skills': ['Python', 'JavaScript', 'React', 'Flask']
            },
            {
                'name': 'Priya Sharma',
                'email': 'priya@example.com',
                'college': 'IIT Madras',
                'year': '2nd Year',
                'course': 'B.Tech IT',
                'bio': 'Full-stack developer with expertise in React and Node.js',
                'github_username': 'priyasharma',
                'skills': ['JavaScript', 'React', 'Node.js']
            },
            {
                'name': 'Arjun Patel',
                'email': 'arjun@example.com',
                'college': 'NIT Trichy',
                'year': '4th Year',
                'course': 'B.Tech CS',
                'bio': 'AI/ML enthusiast working on deep learning projects',
                'github_username': 'arjunpatel',
                'skills': ['Python', 'Machine Learning', 'Deep Learning']
            },
            {
                'name': 'Kavya Nair',
                'email': 'kavya@example.com',
                'college': 'VIT',
                'year': '3rd Year',
                'course': 'B.Tech CSE',
                'bio': 'Mobile app developer specializing in Flutter',
                'github_username': 'kavyanair',
                'skills': ['Flutter', 'JavaScript']
            }
        ]
        
        created_users = []
        for user_data in users_data:
            skills_to_add = user_data.pop('skills', [])
            
            user = User(**user_data, profile_completed=True)
            db.session.add(user)
            db.session.flush()  # Get the user ID
            
            # Add skills to user
            for skill_name in skills_to_add:
                if skill_name in skill_map:
                    user_skill = UserSkill(
                        user_id=user.id,
                        skill_id=skill_map[skill_name].id,
                        proficiency_level='intermediate'
                    )
                    db.session.add(user_skill)
            
            created_users.append(user)
        
        db.session.commit()
        print(f"✅ Created {len(created_users)} users")
        
        # Create sample projects
        projects_data = [
            {
                'title': 'AI Study Assistant',
                'description': 'An intelligent study assistant powered by AI to help students learn more effectively',
                'status': 'open',
                'members_needed': 3,
                'creator': created_users[0],
                'skills': ['Python', 'Machine Learning', 'JavaScript'],
                'team_members': [created_users[1], created_users[2]]
            },
            {
                'title': 'Campus Event Hub',
                'description': 'A platform for students to discover and participate in campus events',
                'status': 'in-progress',
                'members_needed': 4,
                'creator': created_users[1],
                'skills': ['React', 'Node.js', 'Flask'],
                'team_members': [created_users[0], created_users[3]]
            }
        ]
        
        for project_data in projects_data:
            team_members = project_data.pop('team_members', [])
            skills = project_data.pop('skills', [])
            creator = project_data.pop('creator')
            
            project = Project(**project_data, creator_id=creator.id)
            db.session.add(project)
            db.session.flush()
            
            # Add creator as team member
            creator_member = TeamMember(
                project_id=project.id,
                user_id=creator.id,
                role='creator'
            )
            db.session.add(creator_member)
            
            # Add other team members
            for member in team_members:
                team_member = TeamMember(
                    project_id=project.id,
                    user_id=member.id,
                    role='member'
                )
                db.session.add(team_member)
            
            # Add required skills
            for skill_name in skills:
                if skill_name in skill_map:
                    project_skill = ProjectSkill(
                        project_id=project.id,
                        skill_id=skill_map[skill_name].id
                    )
                    db.session.add(project_skill)
        
        db.session.commit()
        print("✅ Created 2 sample projects with teams")
        
        print("\n🎉 Test data created successfully!")
        print(f"   - Users: {User.query.count()}")
        print(f"   - Skills: {Skill.query.count()}")
        print(f"   - Projects: {Project.query.count()}")
        print(f"   - Team Members: {TeamMember.query.count()}")

if __name__ == '__main__':
    try:
        create_test_data()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

