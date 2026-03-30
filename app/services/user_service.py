"""
Business logic layer for user management.
"""
from datetime import datetime
from typing import Optional, Tuple
from app.persistence.user_repository import UserRepository


class UserService:
    """Service for managing user operations with business logic."""
    
    VALID_GROUPS = {'user', 'premium', 'admin'}
    
    def __init__(self, repository: UserRepository):
        """
        Initialize service with repository.
        
        Args:
            repository: UserRepository instance for data access
        """
        self.repository = repository
    
    @staticmethod
    def _calculate_age(birth_year: int) -> int:
        """
        Calculate age from birth year.
        
        Args:
            birth_year: Year of birth
        
        Returns:
            Calculated age
        """
        current_year = datetime.now().year
        return current_year - birth_year
    
    @staticmethod
    def _validate_id(user_id) -> Tuple[bool, Optional[str]]:
        """
        Validate user id.
        
        Args:
            user_id: User id to validate
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(user_id, int):
            return False, "User id must be an integer"
        if user_id <= 0:
            return False, "User id must be positive"
        return True, None
    
    def _validate_user_input(self, data: dict, 
                            allow_partial: bool = False) -> Tuple[bool, Optional[str]]:
        """
        Validate user input data.
        
        Args:
            data: Dictionary with user data
            allow_partial: If True, allows partial data (for PATCH)
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        required_fields = {'firstName', 'lastName', 'birthYear', 'group'}
        
        if not allow_partial:
            missing = required_fields - set(data.keys())
            if missing:
                return False, f"Missing required fields: {', '.join(missing)}"
        
        # Validate firstName
        if 'firstName' in data:
            if not isinstance(data['firstName'], str):
                return False, "firstName must be a string"
            if not data['firstName'].strip():
                return False, "firstName cannot be empty"
            if len(data['firstName']) > 100:
                return False, "firstName cannot exceed 100 characters"
        
        # Validate lastName
        if 'lastName' in data:
            if not isinstance(data['lastName'], str):
                return False, "lastName must be a string"
            if not data['lastName'].strip():
                return False, "lastName cannot be empty"
            if len(data['lastName']) > 100:
                return False, "lastName cannot exceed 100 characters"
        
        # Validate birthYear
        if 'birthYear' in data:
            if not isinstance(data['birthYear'], int):
                return False, "birthYear must be an integer"
            current_year = datetime.now().year
            if data['birthYear'] < 1900 or data['birthYear'] > current_year:
                return False, "birthYear must be between 1900 and current year"
        
        # Validate group
        if 'group' in data:
            if not isinstance(data['group'], str):
                return False, "group must be a string"
            if data['group'] not in self.VALID_GROUPS:
                return False, f"group must be one of: {', '.join(self.VALID_GROUPS)}"
        
        return True, None
    
    def create_user(self, user_data: dict) -> Tuple[Optional[dict], Optional[str]]:
        """
        Create a new user.
        
        Args:
            user_data: Dictionary with user information
        
        Returns:
            Tuple of (created_user_dict, error_message)
        """
        is_valid, error = self._validate_user_input(user_data)
        if not is_valid:
            return None, error
        
        created_user = self.repository.create(user_data)
        age = self._calculate_age(created_user['birthYear'])
        
        return {
            'id': created_user['id'],
            'firstName': created_user['firstName'],
            'lastName': created_user['lastName'],
            'age': age,
            'group': created_user['group']
        }, None
    
    def get_user(self, user_id: int) -> Tuple[Optional[dict], Optional[str]]:
        """
        Retrieve a user by id.
        
        Args:
            user_id: The id of the user to retrieve
        
        Returns:
            Tuple of (user_dict, error_message)
        """
        is_valid, error = self._validate_id(user_id)
        if not is_valid:
            return None, error
        
        user = self.repository.get_by_id(user_id)
        if not user:
            return None, "User not found"
        
        age = self._calculate_age(user['birthYear'])
        
        return {
            'id': user['id'],
            'firstName': user['firstName'],
            'lastName': user['lastName'],
            'age': age,
            'group': user['group']
        }, None
    
    def get_all_users(self) -> list:
        """
        Retrieve all users.
        
        Returns:
            List of all users with calculated age
        """
        users = self.repository.get_all()
        result = []
        
        for user in users:
            age = self._calculate_age(user['birthYear'])
            result.append({
                'id': user['id'],
                'firstName': user['firstName'],
                'lastName': user['lastName'],
                'age': age,
                'group': user['group']
            })
        
        return result
    
    def update_user(self, user_id: int, 
                   user_data: dict) -> Tuple[Optional[dict], Optional[str]]:
        """
        Update user data (partial update allowed).
        
        Args:
            user_id: The id of the user to update
            user_data: Dictionary with fields to update
        
        Returns:
            Tuple of (updated_user_dict, error_message)
        """
        is_valid, error = self._validate_id(user_id)
        if not is_valid:
            return None, error
        
        is_valid, error = self._validate_user_input(user_data, allow_partial=True)
        if not is_valid:
            return None, error
        
        user = self.repository.get_by_id(user_id)
        if not user:
            return None, "User not found"
        
        updated_user = self.repository.update(user_id, user_data)
        age = self._calculate_age(updated_user['birthYear'])
        
        return {
            'id': updated_user['id'],
            'firstName': updated_user['firstName'],
            'lastName': updated_user['lastName'],
            'age': age,
            'group': updated_user['group']
        }, None
    
    def delete_user(self, user_id: int) -> Tuple[bool, Optional[str]]:
        """
        Delete a user by id.
        
        Args:
            user_id: The id of the user to delete
        
        Returns:
            Tuple of (success, error_message)
        """
        is_valid, error = self._validate_id(user_id)
        if not is_valid:
            return False, error
        
        if not self.repository.get_by_id(user_id):
            return False, "User not found"
        
        self.repository.delete(user_id)
        return True, None
