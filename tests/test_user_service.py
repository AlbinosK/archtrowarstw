"""
Unit tests for UserService business logic.
"""
import pytest
from datetime import datetime
from app.services.user_service import UserService
from app.persistence.user_repository import UserRepository


@pytest.fixture
def repository():
    """Fixture providing a fresh UserRepository instance."""
    repo = UserRepository()
    yield repo
    repo.clear()


@pytest.fixture
def service(repository):
    """Fixture providing a UserService instance with test repository."""
    return UserService(repository)


class TestUserServiceValidation:
    """Tests for input validation in UserService."""
    
    def test_validate_id_valid_positive_integer(self, service):
        """Test validation passes for valid positive integers."""
        is_valid, error = service._validate_id(1)
        assert is_valid is True
        assert error is None
    
    def test_validate_id_invalid_zero(self, service):
        """Test validation fails for zero id."""
        is_valid, error = service._validate_id(0)
        assert is_valid is False
        assert error is not None
    
    def test_validate_id_invalid_negative(self, service):
        """Test validation fails for negative id."""
        is_valid, error = service._validate_id(-1)
        assert is_valid is False
        assert error is not None
    
    def test_validate_id_invalid_string(self, service):
        """Test validation fails for string id."""
        is_valid, error = service._validate_id("1")
        assert is_valid is False
        assert error is not None
    
    def test_validate_user_input_valid_data(self, service):
        """Test validation passes for valid user data."""
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is True
        assert error is None
    
    def test_validate_user_input_missing_required_field(self, service):
        """Test validation fails when required field is missing."""
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is False
        assert 'group' in error
    
    def test_validate_user_input_invalid_first_name_type(self, service):
        """Test validation fails for non-string firstName."""
        data = {
            'firstName': 123,
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is False
    
    def test_validate_user_input_empty_first_name(self, service):
        """Test validation fails for empty firstName."""
        data = {
            'firstName': '',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is False
    
    def test_validate_user_input_first_name_too_long(self, service):
        """Test validation fails for firstName exceeding 100 characters."""
        data = {
            'firstName': 'a' * 101,
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is False
    
    def test_validate_user_input_invalid_birth_year_type(self, service):
        """Test validation fails for non-integer birthYear."""
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': '1990',
            'group': 'user'
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is False
    
    def test_validate_user_input_birth_year_too_old(self, service):
        """Test validation fails for birthYear before 1900."""
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1899,
            'group': 'user'
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is False
    
    def test_validate_user_input_birth_year_in_future(self, service):
        """Test validation fails for birthYear in the future."""
        current_year = datetime.now().year
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': current_year + 1,
            'group': 'user'
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is False
    
    def test_validate_user_input_invalid_group(self, service):
        """Test validation fails for invalid group value."""
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'superuser'
        }
        is_valid, error = service._validate_user_input(data)
        assert is_valid is False
    
    def test_validate_user_input_valid_groups(self, service):
        """Test validation passes for all valid group values."""
        for group in ['user', 'premium', 'admin']:
            data = {
                'firstName': 'John',
                'lastName': 'Doe',
                'birthYear': 1990,
                'group': group
            }
            is_valid, error = service._validate_user_input(data)
            assert is_valid is True
    
    def test_validate_user_input_partial_update_allowed(self, service):
        """Test validation allows partial data for updates."""
        data = {'firstName': 'Jane'}
        is_valid, error = service._validate_user_input(data, allow_partial=True)
        assert is_valid is True


class TestUserServiceCreate:
    """Tests for user creation."""
    
    def test_create_user_success(self, service):
        """Test successful user creation."""
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        }
        user, error = service.create_user(data)
        
        assert error is None
        assert user is not None
        assert user['firstName'] == 'John'
        assert user['lastName'] == 'Doe'
        assert user['group'] == 'user'
        assert 'id' in user
        assert 'age' in user
        assert user['id'] > 0
    
    def test_create_user_calculates_age(self, service):
        """Test that age is calculated correctly on creation."""
        current_year = datetime.now().year
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': current_year - 30,
            'group': 'user'
        }
        user, error = service.create_user(data)
        
        assert user['age'] == 30
    
    def test_create_user_invalid_data(self, service):
        """Test user creation fails with invalid data."""
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 'invalid',
            'group': 'user'
        }
        user, error = service.create_user(data)
        
        assert error is not None
        assert user is None


class TestUserServiceRead:
    """Tests for retrieving users."""
    
    def test_get_user_success(self, service):
        """Test successful user retrieval."""
        # Create a user first
        create_data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        }
        created_user, _ = service.create_user(create_data)
        
        # Retrieve the user
        user, error = service.get_user(created_user['id'])
        
        assert error is None
        assert user is not None
        assert user['firstName'] == 'John'
        assert user['id'] == created_user['id']
    
    def test_get_user_not_found(self, service):
        """Test retrieving non-existent user."""
        user, error = service.get_user(999)
        
        assert error == "User not found"
        assert user is None
    
    def test_get_user_invalid_id(self, service):
        """Test retrieving user with invalid id."""
        user, error = service.get_user(-1)
        
        assert error is not None
        assert user is None
    
    def test_get_all_users_empty(self, service):
        """Test retrieving users when none exist."""
        users = service.get_all_users()
        
        assert users == []
    
    def test_get_all_users_multiple(self, service):
        """Test retrieving multiple users."""
        # Create multiple users
        for i in range(3):
            service.create_user({
                'firstName': f'User{i}',
                'lastName': 'Test',
                'birthYear': 1990,
                'group': 'user'
            })
        
        users = service.get_all_users()
        
        assert len(users) == 3
        assert all('id' in u and 'age' in u for u in users)


class TestUserServiceUpdate:
    """Tests for updating users."""
    
    def test_update_user_success(self, service):
        """Test successful user update."""
        # Create a user first
        created_user, _ = service.create_user({
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        })
        
        # Update the user
        update_data = {'firstName': 'Jane'}
        user, error = service.update_user(created_user['id'], update_data)
        
        assert error is None
        assert user['firstName'] == 'Jane'
        assert user['lastName'] == 'Doe'
    
    def test_update_user_not_found(self, service):
        """Test updating non-existent user."""
        user, error = service.update_user(999, {'firstName': 'Jane'})
        
        assert error == "User not found"
        assert user is None
    
    def test_update_user_invalid_id(self, service):
        """Test updating with invalid id."""
        user, error = service.update_user(-1, {'firstName': 'Jane'})
        
        assert error is not None
        assert user is None
    
    def test_update_user_invalid_data(self, service):
        """Test updating with invalid data."""
        created_user, _ = service.create_user({
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        })
        
        user, error = service.update_user(created_user['id'], {'birthYear': 'invalid'})
        
        assert error is not None
        assert user is None
    
    def test_update_user_partial(self, service):
        """Test partial update of user."""
        created_user, _ = service.create_user({
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        })
        
        # Update only firstName
        user, error = service.update_user(created_user['id'], {'firstName': 'Jane'})
        
        assert error is None
        assert user['firstName'] == 'Jane'
        assert user['lastName'] == 'Doe'


class TestUserServiceDelete:
    """Tests for deleting users."""
    
    def test_delete_user_success(self, service):
        """Test successful user deletion."""
        created_user, _ = service.create_user({
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990,
            'group': 'user'
        })
        
        success, error = service.delete_user(created_user['id'])
        
        assert success is True
        assert error is None
        
        # Verify user is deleted
        user, _ = service.get_user(created_user['id'])
        assert user is None
    
    def test_delete_user_not_found(self, service):
        """Test deleting non-existent user."""
        success, error = service.delete_user(999)
        
        assert success is False
        assert error == "User not found"
    
    def test_delete_user_invalid_id(self, service):
        """Test deleting with invalid id."""
        success, error = service.delete_user(-1)
        
        assert success is False
        assert error is not None


class TestUserServiceAge:
    """Tests for age calculation."""
    
    def test_age_calculation(self, service):
        """Test age calculation with known values."""
        current_year = datetime.now().year
        age = service._calculate_age(current_year - 30)
        
        assert age == 30
    
    def test_age_for_birth_year_1900(self, service):
        """Test age calculation for year 1900."""
        current_year = datetime.now().year
        age = service._calculate_age(1900)
        
        assert age == current_year - 1900
