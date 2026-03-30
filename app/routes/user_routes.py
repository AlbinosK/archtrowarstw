"""
Presentation layer - Flask routes for user management API.
"""
from flask import Blueprint, request, jsonify
from app.services.user_service import UserService
from app.persistence.user_repository import UserRepository

# Create blueprint
user_bp = Blueprint('users', __name__, url_prefix='/users')

# Initialize repository and service
# In a real application, this would be injected via dependency injection
_repository = UserRepository()
_service = UserService(_repository)


@user_bp.route('', methods=['GET'])
def get_users():
    """
    GET /users
    Returns a list of all registered users.
    """
    users = _service.get_all_users()
    return jsonify(users), 200


@user_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """
    GET /users/<id>
    Returns the specified user.
    """
    user, error = _service.get_user(user_id)
    
    if error:
        if error == "User not found":
            return jsonify({'error': error}), 404
        return jsonify({'error': error}), 400
    
    return jsonify(user), 200


@user_bp.route('', methods=['POST'])
def create_user():
    """
    POST /users
    Creates a new user.
    """
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 400
    
    data = request.get_json()
    
    # Check if data is None (empty body)
    if data is None:
        return jsonify({'error': 'Request body cannot be empty'}), 400
    
    user, error = _service.create_user(data)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify(user), 201


@user_bp.route('/<int:user_id>', methods=['PATCH'])
def update_user(user_id):
    """
    PATCH /users/<id>
    Updates user data (partial update allowed).
    """
    if not request.is_json:
        return jsonify({'error': 'Content-Type must be application/json'}), 400
    
    data = request.get_json()
    
    # Check if data is None (empty body)
    if data is None:
        return jsonify({'error': 'Request body cannot be empty'}), 400
    
    # Check if no fields provided
    if not data:
        return jsonify({'error': 'At least one field must be provided'}), 400
    
    user, error = _service.update_user(user_id, data)
    
    if error:
        if error == "User not found":
            return jsonify({'error': error}), 404
        return jsonify({'error': error}), 400
    
    return jsonify(user), 200


@user_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """
    DELETE /users/<id>
    Deletes the specified user.
    """
    success, error = _service.delete_user(user_id)
    
    if not success:
        if error == "User not found":
            return jsonify({'error': error}), 404
        return jsonify({'error': error}), 400
    
    return '', 204


# Error handler for invalid JSON
@user_bp.errorhandler(400)
def bad_request(error):
    """Handle bad request errors."""
    return jsonify({'error': 'Invalid request'}), 400


# Global error handler for 404
@user_bp.app_errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404
