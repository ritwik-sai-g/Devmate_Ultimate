"""
User-related API routes
"""
from flask import Blueprint, request, jsonify
from models.user import User, Skill, UserSkill, Interest, db
from utils.decorators import login_required_json
from flask_login import login_required, current_user

users_bp = Blueprint('users', __name__, url_prefix='/api/users')


@users_bp.route('', methods=['GET'])
@login_required_json
def get_users():
    """Get all users with optional filters"""
    college = request.args.get('college')
    skill = request.args.get('skill')
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = User.query
    
    # Apply filters
    if college:
        query = query.filter(User.college.contains(college))
    
    if search:
        query = query.filter(
            db.or_(
                User.name.contains(search),
                User.email.contains(search),
                User.college.contains(search)
            )
        )
    
    # Pagination
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    users = pagination.items
    
    return jsonify({
        'users': [user.to_dict() for user in users],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200


@users_bp.route('/<int:user_id>', methods=['GET'])
@login_required_json
def get_user(user_id):
    """Get user by ID"""
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict()), 200


@users_bp.route('/<int:user_id>', methods=['PUT'])
@login_required_json
def update_user(user_id):
    """Update user profile"""
    # Only allow users to update their own profile
    if current_user.id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        user.update_profile(data)
        db.session.commit()
        return jsonify(user.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@users_bp.route('/search', methods=['GET'])
@login_required_json
def search_users():
    """Search users by skills, college, etc."""
    query_param = request.args.get('q', '')
    
    if not query_param:
        return jsonify({'users': []}), 200
    
    users = User.query.filter(
        db.or_(
            User.name.contains(query_param),
            User.college.contains(query_param),
            User.course.contains(query_param)
        )
    ).limit(20).all()
    
    return jsonify({'users': [user.to_dict() for user in users]}), 200


@users_bp.route('/<int:user_id>/skills', methods=['POST'])
@login_required_json
def add_user_skill(user_id):
    """Add a skill to user's profile"""
    if current_user.id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    skill_name = data.get('skill_name')
    category = data.get('category', 'general')
    proficiency = data.get('proficiency_level', 'intermediate')
    
    if not skill_name:
        return jsonify({'error': 'Skill name is required'}), 400
    
    # Find or create skill
    skill = Skill.query.filter_by(name=skill_name).first()
    if not skill:
        skill = Skill(name=skill_name, category=category)
        db.session.add(skill)
        db.session.flush()
    
    # Check if user already has this skill
    existing = UserSkill.query.filter_by(user_id=user_id, skill_id=skill.id).first()
    if existing:
        return jsonify({'error': 'User already has this skill'}), 400
    
    # Add skill to user
    user_skill = UserSkill(
        user_id=user_id,
        skill_id=skill.id,
        proficiency_level=proficiency
    )
    db.session.add(user_skill)
    db.session.commit()
    
    return jsonify({'message': 'Skill added successfully'}), 201


@users_bp.route('/skills', methods=['GET'])
@login_required_json
def get_all_skills():
    """Get all available skills"""
    category = request.args.get('category')
    
    query = Skill.query
    
    if category:
        query = query.filter_by(category=category)
    
    skills = query.all()
    return jsonify({'skills': [skill.to_dict() for skill in skills]}), 200


@users_bp.route('/interests', methods=['POST'])
@login_required_json
def add_interest():
    """Add an interest to user's profile"""
    data = request.get_json()
    interest_name = data.get('interest_name')
    
    if not interest_name:
        return jsonify({'error': 'Interest name is required'}), 400
    
    # Check if user already has this interest
    existing = Interest.query.filter_by(
        user_id=current_user.id, 
        interest_name=interest_name
    ).first()
    
    if existing:
        return jsonify({'error': 'User already has this interest'}), 400
    
    # Add interest
    interest = Interest(
        user_id=current_user.id,
        interest_name=interest_name
    )
    db.session.add(interest)
    db.session.commit()
    
    return jsonify({'message': 'Interest added successfully'}), 201

