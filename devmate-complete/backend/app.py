"""
DevMate - Main Flask Application
Student Developer Collaboration Platform
"""
from flask import Flask, jsonify, request
from flask_login import LoginManager
from flask_cors import CORS
from flask_migrate import Migrate
from flask_mail import Mail
from config import config
from models import db
from models.user import User

# Import routes
from routes.auth import auth_bp
from routes.users import users_bp
from routes.projects import projects_bp
from routes.teams import teams_bp


def create_app(config_name='development'):
    """Factory function to create and configure Flask app"""

    # Initialize Flask app
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    mail = Mail(app)  # Initialize Flask-Mail

    # CORS configuration for development - Allow all origins
    CORS(app,
         resources={r"/api/*": {"origins": "*"}},
         supports_credentials=True,
         allow_headers=['Content-Type', 'Authorization',
                        'X-Requested-With', 'Accept'],
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS', 'PATCH'],
         expose_headers=['Content-Type', 'Set-Cookie'],
         max_age=3600)

    migrate = Migrate(app, db)

    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.session_protection = 'strong'
    login_manager.login_view = 'auth.google_login'

    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login"""
        return User.query.get(int(user_id))

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(teams_bp)

    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        """Root endpoint with API information"""
        return jsonify({
            'message': 'DevMate API',
            'version': '1.0.0',
            'endpoints': {
                'health': '/api/health',
                'demo_users': '/api/demo/users',
                'auth': '/api/auth/*',
                'users': '/api/users/*',
                'projects': '/api/projects/*',
                'teams': '/api/teams/*'
            },
            'docs': 'See API_ENDPOINTS.md for full documentation'
        }), 200

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500

    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'message': 'DevMate API is running',
            'version': '1.0.0'
        }), 200

    # Add a simple demo endpoint for testing
    @app.route('/api/demo/users', methods=['GET'])
    def demo_users():
        """Demo endpoint to get users without auth"""
        try:
            users = User.query.limit(5).all()
            return jsonify({
                'users': [user.to_dict() for user in users],
                'total': len(users),
                'message': 'This is demo data without authentication'
            }), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return app


if __name__ == '__main__':
    app = create_app('development')
    app.run(debug=True, host='0.0.0.0', port=5000)
