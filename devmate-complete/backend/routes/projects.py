"""
Project-related API routes
"""
from flask import Blueprint, request, jsonify
from models.project import Project, ProjectSkill, TeamMember, JoinRequest, db
from models.user import Skill, User
from utils.decorators import login_required_json
from flask_login import current_user
from datetime import datetime

projects_bp = Blueprint('projects', __name__, url_prefix='/api/projects')


@projects_bp.route('', methods=['GET'])
@login_required_json
def get_projects():
    """Get all projects with optional filters"""
    status = request.args.get('status')
    college = request.args.get('college')
    skill = request.args.get('skill')
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Project.query
    
    # Apply filters
    if status:
        query = query.filter(Project.status == status)
    
    if college:
        query = query.filter(
            db.or_(
                Project.college_preference == college,
                Project.college_preference == 'any'
            )
        )
    
    if search:
        query = query.filter(
            db.or_(
                Project.title.contains(search),
                Project.description.contains(search)
            )
        )
    
    # Pagination
    pagination = query.order_by(Project.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    projects = pagination.items
    
    return jsonify({
        'projects': [project.to_dict() for project in projects],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200


@projects_bp.route('/user/<int:user_id>', methods=['GET'])
@login_required_json
def get_user_projects(user_id: int):
    """Get projects created by a specific user."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    pagination = Project.query.filter_by(creator_id=user_id).order_by(Project.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify({
        'projects': [p.to_dict() for p in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200


@projects_bp.route('/<int:project_id>', methods=['GET'])
@login_required_json
def get_project(project_id):
    """Get project by ID"""
    project = Project.query.get_or_404(project_id)
    return jsonify(project.to_dict()), 200


@projects_bp.route('', methods=['POST'])
@login_required_json
def create_project():
    """Create a new project"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Validate required fields
    required_fields = ['title', 'description']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    try:
        # Create project
        project = Project(
            title=data['title'],
            description=data['description'],
            status=data.get('status', 'open'),
            members_needed=data.get('members_needed', 3),
            college_preference=data.get('college_preference', 'any'),
            creator_id=current_user.id
        )
        db.session.add(project)
        db.session.flush()
        
        # Add creator as team member
        creator_member = TeamMember(
            project_id=project.id,
            user_id=current_user.id,
            role='creator'
        )
        db.session.add(creator_member)
        
        # Add required skills if provided
        if 'required_skills' in data:
            for skill_data in data['required_skills']:
                skill_name = skill_data.get('name') or skill_data
                skill = Skill.query.filter_by(name=skill_name).first()
                
                if skill:
                    project_skill = ProjectSkill(
                        project_id=project.id,
                        skill_id=skill.id
                    )
                    db.session.add(project_skill)
        
        db.session.commit()
        return jsonify(project.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@projects_bp.route('/<int:project_id>', methods=['PUT'])
@login_required_json
def update_project(project_id):
    """Update a project"""
    project = Project.query.get_or_404(project_id)
    
    # Only creator can update
    if project.creator_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        # Update project fields
        allowed_fields = ['title', 'description', 'status', 'members_needed', 'college_preference']
        for field in allowed_fields:
            if field in data:
                setattr(project, field, data[field])
        
        project.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify(project.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@projects_bp.route('/<int:project_id>', methods=['DELETE'])
@login_required_json
def delete_project(project_id):
    """Delete a project"""
    project = Project.query.get_or_404(project_id)
    
    # Only creator can delete
    if project.creator_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        db.session.delete(project)
        db.session.commit()
        return jsonify({'message': 'Project deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@projects_bp.route('/<int:project_id>/join', methods=['POST'])
@login_required_json
def join_project(project_id):
    """Request to join a project team (creates a join request)"""
    
    project = Project.query.get_or_404(project_id)
    
    # Check if project is open
    if project.status not in ['open', 'in-progress']:
        return jsonify({'error': 'Project is not accepting new members'}), 400
    
    # Check if user is already a member
    existing_member = project.team_members.filter_by(user_id=current_user.id).first()
    if existing_member:
        return jsonify({'error': 'You are already a team member'}), 400
    
    # Check if there's already a pending request
    existing_request = JoinRequest.query.filter_by(
        project_id=project_id,
        user_id=current_user.id,
        status='pending'
    ).first()
    if existing_request:
        return jsonify({'error': 'You already have a pending request for this project'}), 400
    
    try:
        data = request.get_json() or {}
        message = data.get('message', '')
        
        # Create join request
        join_request = JoinRequest(
            project_id=project_id,
            user_id=current_user.id,
            status='pending',
            message=message
        )
        db.session.add(join_request)
        db.session.commit()
        
        return jsonify({
            'message': 'Join request sent successfully. The project creator will review your request.',
            'request_id': join_request.id
        }), 201
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@projects_bp.route('/<int:project_id>/join-requests', methods=['GET'])
@login_required_json
def get_join_requests(project_id):
    """Get all pending join requests for a project (only creator can see)"""
    
    project = Project.query.get_or_404(project_id)
    
    # Only creator can see join requests
    if project.creator_id != current_user.id:
        return jsonify({'error': 'Only project creator can view join requests'}), 403
    
    status_filter = request.args.get('status', 'pending')  # pending, accepted, rejected, all
    
    query = JoinRequest.query.filter_by(project_id=project_id)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    requests = query.order_by(JoinRequest.created_at.desc()).all()
    
    return jsonify({
        'requests': [req.to_dict(include_user=True, include_project=False) for req in requests]
    }), 200


@projects_bp.route('/join-requests/my-requests', methods=['GET'])
@login_required_json
def get_my_join_requests():
    """Get all join requests created by current user"""
    
    requests = JoinRequest.query.filter_by(user_id=current_user.id)\
        .order_by(JoinRequest.created_at.desc()).all()
    
    return jsonify({
        'requests': [req.to_dict(include_user=False, include_project=True) for req in requests]
    }), 200


@projects_bp.route('/join-requests/pending-for-me', methods=['GET'])
@login_required_json
def get_pending_join_requests_for_creator():
    """Get all pending join requests for projects where current user is the creator"""
    
    # Get all projects where current user is creator
    my_projects = Project.query.filter_by(creator_id=current_user.id).all()
    project_ids = [p.id for p in my_projects]
    
    if not project_ids:
        return jsonify({'requests': []}), 200
    
    # Get all pending join requests for these projects
    requests = JoinRequest.query.filter(
        JoinRequest.project_id.in_(project_ids),
        JoinRequest.status == 'pending'
    ).order_by(JoinRequest.created_at.desc()).all()
    
    # Format response with project title
    result = []
    for req in requests:
        req_dict = req.to_dict(include_user=True, include_project=False)
        if req.project:
            req_dict['project_title'] = req.project.title
            req_dict['project_id'] = req.project.id
        result.append(req_dict)
    
    return jsonify({
        'requests': result
    }), 200


@projects_bp.route('/join-requests/<int:request_id>/accept', methods=['POST'])
@login_required_json
def accept_join_request(request_id):
    """Accept a join request and add user to team"""
    
    join_request = JoinRequest.query.get_or_404(request_id)
    project = join_request.project
    
    # Only creator can accept requests
    if project.creator_id != current_user.id:
        return jsonify({'error': 'Only project creator can accept requests'}), 403
    
    # Check if request is still pending
    if join_request.status != 'pending':
        return jsonify({'error': f'Request has already been {join_request.status}'}), 400
    
    # Check if project is still accepting members
    if project.status not in ['open', 'in-progress']:
        return jsonify({'error': 'Project is not accepting new members'}), 400
    
    try:
        # Add user to team
        success, message = project.add_member(join_request.user, role='member')
        if not success:
            return jsonify({'error': message}), 400
        
        # Update request status
        join_request.status = 'accepted'
        db.session.commit()
        
        return jsonify({
            'message': 'Join request accepted. User has been added to the team.',
            'project': project.to_dict()
        }), 200
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@projects_bp.route('/join-requests/<int:request_id>/reject', methods=['POST'])
@login_required_json
def reject_join_request(request_id):
    """Reject a join request"""
    
    join_request = JoinRequest.query.get_or_404(request_id)
    project = join_request.project
    
    # Only creator can reject requests
    if project.creator_id != current_user.id:
        return jsonify({'error': 'Only project creator can reject requests'}), 403
    
    # Check if request is still pending
    if join_request.status != 'pending':
        return jsonify({'error': f'Request has already been {join_request.status}'}), 400
    
    try:
        # Update request status
        join_request.status = 'rejected'
        db.session.commit()
        
        return jsonify({
            'message': 'Join request rejected.'
        }), 200
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@projects_bp.route('/<int:project_id>/leave', methods=['DELETE'])
@login_required_json
def leave_project(project_id):
    """Leave a project team"""
    project = Project.query.get_or_404(project_id)
    
    # Can't leave if you're the creator
    if project.creator_id == current_user.id:
        return jsonify({'error': 'Creator cannot leave the project'}), 400
    
    try:
        success, message = project.remove_member(current_user.id)
        db.session.commit()
        
        if success:
            return jsonify({'message': message}), 200
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

