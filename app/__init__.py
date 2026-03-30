from flask import Flask


def create_app():
    """Factory function for creating Flask application instance."""
    app = Flask(__name__)
    
    # Register blueprints
    from app.routes.user_routes import user_bp
    app.register_blueprint(user_bp)
    
    return app
