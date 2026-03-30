"""
Persistence layer for user data storage.
"""


class UserRepository:
    """Repository for managing user data in memory."""
    
    def __init__(self):
        """Initialize repository with empty user storage and id counter."""
        self._users = {}  # Dictionary to store users by id
        self._next_id = 1  # Counter for generating user ids
    
    def create(self, user_data: dict) -> dict:
        """
        Create a new user and store it in repository.
        
        Args:
            user_data: Dictionary containing user information
                      (firstName, lastName, birthYear, group)
        
        Returns:
            Dictionary with created user including id and calculated age
        """
        user_id = self._next_id
        self._next_id += 1
        
        user = {
            'id': user_id,
            'firstName': user_data['firstName'],
            'lastName': user_data['lastName'],
            'birthYear': user_data['birthYear'],
            'group': user_data['group']
        }
        
        self._users[user_id] = user
        return user
    
    def get_by_id(self, user_id: int) -> dict:
        """
        Retrieve user by id.
        
        Args:
            user_id: The id of the user to retrieve
        
        Returns:
            Dictionary with user data or None if not found
        """
        return self._users.get(user_id)
    
    def get_all(self) -> list:
        """
        Retrieve all users.
        
        Returns:
            List of all users stored in repository
        """
        return list(self._users.values())
    
    def update(self, user_id: int, user_data: dict) -> dict:
        """
        Update user data.
        
        Args:
            user_id: The id of the user to update
            user_data: Dictionary with fields to update
        
        Returns:
            Updated user dictionary or None if user not found
        """
        if user_id not in self._users:
            return None
        
        user = self._users[user_id]
        
        if 'firstName' in user_data:
            user['firstName'] = user_data['firstName']
        if 'lastName' in user_data:
            user['lastName'] = user_data['lastName']
        if 'birthYear' in user_data:
            user['birthYear'] = user_data['birthYear']
        if 'group' in user_data:
            user['group'] = user_data['group']
        
        return user
    
    def delete(self, user_id: int) -> bool:
        """
        Delete user by id.
        
        Args:
            user_id: The id of the user to delete
        
        Returns:
            True if user was deleted, False if user not found
        """
        if user_id in self._users:
            del self._users[user_id]
            return True
        return False
    
    def clear(self) -> None:
        """Clear all users from repository (useful for testing)."""
        self._users.clear()
        self._next_id = 1
