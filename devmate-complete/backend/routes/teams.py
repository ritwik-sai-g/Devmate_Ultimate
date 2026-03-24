"""
Team-related API routes
"""
from flask import Blueprint, request, jsonify
from models.project import Project, TeamMember, db
from utils.decorators import login_required_json
from flask_login import current_user

teams_bp = Blueprint('teams', __name__, url_prefix='/api/teams')


@teams_bp.route('/my-teams', methods=['GET'])
@login_required_json
def get_my_teams():
    """Get all teams the current user is part of (as member or creator)"""
    # Get teams where user is a team member
    team_memberships = TeamMember.query.filter_by(user_id=current_user.id).all()
    
    # Get project IDs where user is a member
    member_project_ids = {m.project_id for m in team_memberships}
    
    # Also get projects where user is the creator (in case creator wasn't added as member)
    created_projects = Project.query.filter_by(creator_id=current_user.id).all()
    
    teams = []
    processed_project_ids = set()
    
    # Add teams from memberships
    for membership in team_memberships:
        project = Project.query.get(membership.project_id)
        if project:
            teams.append({
                'project': project.to_dict(),
                'role': membership.role,
                'joined_at': membership.joined_at.isoformat() if membership.joined_at else None
            })
            processed_project_ids.add(project.id)
    
    # Add projects where user is creator but might not be in TeamMember table
    for project in created_projects:
        if project.id not in processed_project_ids:
            # Check if creator exists as team member (should exist, but handle edge case)
            creator_member = TeamMember.query.filter_by(
                project_id=project.id,
                user_id=current_user.id
            ).first()
            
            if creator_member:
                # Should have been added above, but include it anyway
                role = creator_member.role
                joined_at = creator_member.joined_at.isoformat() if creator_member.joined_at else None
            else:
                # Edge case: creator not in TeamMember table - add them now
                creator_member = TeamMember(
                    project_id=project.id,
                    user_id=current_user.id,
                    role='creator'
                )
                db.session.add(creator_member)
                try:
                    db.session.commit()
                except Exception:
                    db.session.rollback()
                role = 'creator'
                joined_at = None
            
            teams.append({
                'project': project.to_dict(),
                'role': role,
                'joined_at': joined_at
            })
            processed_project_ids.add(project.id)
    
    return jsonify({'teams': teams}), 200


@teams_bp.route('/<int:project_id>/members', methods=['GET'])
@login_required_json
def get_team_members(project_id):
    """Get all members of a project team"""
    project = Project.query.get_or_404(project_id)
    
    # Check if user is a member
    is_member = TeamMember.query.filter_by(
        project_id=project_id, 
        user_id=current_user.id
    ).first()
    
    if not is_member:
        return jsonify({'error': 'Not a team member'}), 403
    
    team_members = project.team_members.all()
    
    return jsonify({
        'members': [member.to_dict() for member in team_members]
    }), 200


@teams_bp.route('/<int:project_id>/members', methods=['POST'])
@login_required_json
def add_team_member(project_id):
    """Add a member to a project team"""
    project = Project.query.get_or_404(project_id)
    
    # Only creator can add members
    if project.creator_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    user_id = data.get('user_id')
    role = data.get('role', 'member')
    
    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400
    
    from models.user import User
    user = User.query.get_or_404(user_id)
    
    try:
        success, message = project.add_member(user, role)
        db.session.commit()
        
        if success:
            return jsonify({'message': message}), 201
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@teams_bp.route('/<int:project_id>/members/<int:user_id>', methods=['DELETE'])
@login_required_json
def remove_team_member(project_id, user_id):
    """Remove a member from a project team"""
    project = Project.query.get_or_404(project_id)
    
    # Can remove self or creator can remove anyone
    if project.creator_id != current_user.id and current_user.id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        success, message = project.remove_member(user_id)
        db.session.commit()
        
        if success:
            return jsonify({'message': message}), 200
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

