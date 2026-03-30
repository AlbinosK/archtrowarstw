"""
Integration tests for user API endpoints.
"""
import pytest
import json
from app import create_app


@pytest.fixture
def app():
    """Fixture providing Flask app instance for testing."""
    app = create_app()
    app.config['TESTING'] = True
    yield app


@pytest.fixture
def client(app):
    """Fixture providing test client."""
    return app.test_client()


@pytest.fixture
def valid_user_data():
    """Fixture providing valid user data."""
    return {
        'firstName': 'John',
        'lastName': 'Doe',
        'birthYear': 1990,
        'group': 'user'
    }


class TestGetUsersEndpoint:
    """Tests for GET /users endpoint."""
    
    def test_get_users_empty_list(self, client):
        """Test getting users when list is empty."""
        response = client.get('/users')
        
        assert response.status_code == 200
        assert response.json == []
    
    def test_get_users_returns_all_users(self, client, valid_user_data):
        """Test getting all users."""
        # Create multiple users
        for i in range(3):
            user_data = valid_user_data.copy()
            user_data['firstName'] = f'User{i}'
            client.post('/users', 
                       json=user_data,
                       content_type='application/json')
        
        response = client.get('/users')
        
        assert response.status_code == 200
        assert len(response.json) == 3
        assert all('id' in u and 'age' in u for u in response.json)
    
    def test_get_users_returns_calculated_age(self, client, valid_user_data):
        """Test that returned users include calculated age."""
        client.post('/users', json=valid_user_data, content_type='application/json')
        
        response = client.get('/users')
        
        assert response.status_code == 200
        users = response.json
        assert len(users) == 1
        assert 'age' in users[0]
        assert isinstance(users[0]['age'], int)


class TestGetUserByIdEndpoint:
    """Tests for GET /users/<id> endpoint."""
    
    def test_get_user_by_id_success(self, client, valid_user_data):
        """Test successfully retrieving a user by id."""
        # Create a user
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        user_id = create_response.json['id']
        
        # Get the user
        response = client.get(f'/users/{user_id}')
        
        assert response.status_code == 200
        user = response.json
        assert user['id'] == user_id
        assert user['firstName'] == 'John'
    
    def test_get_user_by_id_not_found(self, client):
        """Test retrieving non-existent user."""
        response = client.get('/users/999')
        
        assert response.status_code == 404
        assert 'error' in response.json
    
    def test_get_user_by_id_invalid_id_string(self, client):
        """Test retrieving with non-integer id in URL."""
        response = client.get('/users/invalid')
        
        # Flask returns 404 for URL that doesn't match route pattern
        assert response.status_code == 404


class TestCreateUserEndpoint:
    """Tests for POST /users endpoint."""
    
    def test_create_user_success(self, client, valid_user_data):
        """Test successfully creating a user."""
        response = client.post('/users',
                              json=valid_user_data,
                              content_type='application/json')
        
        assert response.status_code == 201
        user = response.json
        assert 'id' in user
        assert user['firstName'] == 'John'
        assert user['lastName'] == 'Doe'
        assert user['group'] == 'user'
        assert 'age' in user
    
    def test_create_user_missing_content_type(self, client, valid_user_data):
        """Test creating user without JSON content type."""
        response = client.post('/users', data=json.dumps(valid_user_data))
        
        assert response.status_code == 400
        assert 'error' in response.json
    
    def test_create_user_empty_body(self, client):
        """Test creating user with empty request body."""
        response = client.post('/users',
                              json=None,
                              content_type='application/json')
        
        assert response.status_code == 400
        assert 'error' in response.json
    
    def test_create_user_missing_field(self, client):
        """Test creating user with missing required field."""
        data = {
            'firstName': 'John',
            'lastName': 'Doe',
            'birthYear': 1990
        }
        response = client.post('/users',
                              json=data,
                              content_type='application/json')
        
        assert response.status_code == 400
        assert 'error' in response.json
    
    def test_create_user_invalid_first_name(self, client, valid_user_data):
        """Test creating user with invalid firstName."""
        data = valid_user_data.copy()
        data['firstName'] = 123
        
        response = client.post('/users',
                              json=data,
                              content_type='application/json')
        
        assert response.status_code == 400
        assert 'error' in response.json
    
    def test_create_user_invalid_birth_year(self, client, valid_user_data):
        """Test creating user with invalid birthYear."""
        data = valid_user_data.copy()
        data['birthYear'] = 1800
        
        response = client.post('/users',
                              json=data,
                              content_type='application/json')
        
        assert response.status_code == 400
        assert 'error' in response.json
    
    def test_create_user_invalid_group(self, client, valid_user_data):
        """Test creating user with invalid group."""
        data = valid_user_data.copy()
        data['group'] = 'superuser'
        
        response = client.post('/users',
                              json=data,
                              content_type='application/json')
        
        assert response.status_code == 400
        assert 'error' in response.json
    
    def test_create_user_all_valid_groups(self, client, valid_user_data):
        """Test creating users with all valid group values."""
        for group in ['user', 'premium', 'admin']:
            data = valid_user_data.copy()
            data['group'] = group
            
            response = client.post('/users',
                                  json=data,
                                  content_type='application/json')
            
            assert response.status_code == 201
            assert response.json['group'] == group
    
    def test_create_user_generates_unique_ids(self, client, valid_user_data):
        """Test that created users have unique ids."""
        id1 = client.post('/users',
                         json=valid_user_data,
                         content_type='application/json').json['id']
        
        id2 = client.post('/users',
                         json=valid_user_data,
                         content_type='application/json').json['id']
        
        assert id1 != id2


class TestUpdateUserEndpoint:
    """Tests for PATCH /users/<id> endpoint."""
    
    def test_update_user_success(self, client, valid_user_data):
        """Test successfully updating a user."""
        # Create a user
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        user_id = create_response.json['id']
        
        # Update the user
        update_data = {'firstName': 'Jane'}
        response = client.patch(f'/users/{user_id}',
                               json=update_data,
                               content_type='application/json')
        
        assert response.status_code == 200
        user = response.json
        assert user['firstName'] == 'Jane'
        assert user['lastName'] == 'Doe'
    
    def test_update_user_not_found(self, client):
        """Test updating non-existent user."""
        response = client.patch('/users/999',
                               json={'firstName': 'Jane'},
                               content_type='application/json')
        
        assert response.status_code == 404
        assert 'error' in response.json
    
    def test_update_user_empty_body(self, client, valid_user_data):
        """Test updating with empty request body."""
        # Create a user
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        user_id = create_response.json['id']
        
        # Try to update with empty body
        response = client.patch(f'/users/{user_id}',
                               json={},
                               content_type='application/json')
        
        assert response.status_code == 400
    
    def test_update_user_no_fields_provided(self, client, valid_user_data):
        """Test updating with empty JSON object."""
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        user_id = create_response.json['id']
        
        response = client.patch(f'/users/{user_id}',
                               json={},
                               content_type='application/json')
        
        assert response.status_code == 400
    
    def test_update_user_invalid_data(self, client, valid_user_data):
        """Test updating with invalid data."""
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        user_id = create_response.json['id']
        
        response = client.patch(f'/users/{user_id}',
                               json={'birthYear': 'invalid'},
                               content_type='application/json')
        
        assert response.status_code == 400
    
    def test_update_user_partial_multiple_fields(self, client, valid_user_data):
        """Test updating multiple fields at once."""
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        user_id = create_response.json['id']
        
        update_data = {
            'firstName': 'Jane',
            'group': 'premium'
        }
        response = client.patch(f'/users/{user_id}',
                               json=update_data,
                               content_type='application/json')
        
        assert response.status_code == 200
        user = response.json
        assert user['firstName'] == 'Jane'
        assert user['group'] == 'premium'
    
    def test_update_user_missing_content_type(self, client, valid_user_data):
        """Test updating without JSON content type."""
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        user_id = create_response.json['id']
        
        response = client.patch(f'/users/{user_id}',
                               data=json.dumps({'firstName': 'Jane'}))
        
        assert response.status_code == 400


class TestDeleteUserEndpoint:
    """Tests for DELETE /users/<id> endpoint."""
    
    def test_delete_user_success(self, client, valid_user_data):
        """Test successfully deleting a user."""
        # Create a user
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        user_id = create_response.json['id']
        
        # Delete the user
        response = client.delete(f'/users/{user_id}')
        
        assert response.status_code == 204
        assert response.data == b''
        
        # Verify user is deleted
        get_response = client.get(f'/users/{user_id}')
        assert get_response.status_code == 404
    
    def test_delete_user_not_found(self, client):
        """Test deleting non-existent user."""
        response = client.delete('/users/999')
        
        assert response.status_code == 404
        assert 'error' in response.json
    
    def test_delete_user_invalid_id_string(self, client):
        """Test deleting with non-integer id in URL."""
        response = client.delete('/users/invalid')
        
        assert response.status_code == 404


class TestErrorHandling:
    """Tests for error handling and HTTP status codes."""
    
    def test_invalid_endpoint(self, client):
        """Test accessing invalid endpoint."""
        response = client.get('/invalid')
        
        assert response.status_code == 404
    
    def test_wrong_http_method(self, client):
        """Test using wrong HTTP method."""
        response = client.put('/users')
        
        assert response.status_code == 405  # Method Not Allowed
    
    def test_response_content_type(self, client, valid_user_data):
        """Test that responses have correct content type."""
        response = client.post('/users',
                              json=valid_user_data,
                              content_type='application/json')
        
        assert response.content_type == 'application/json'


class TestIntegrationFlow:
    """Integration tests for complete user management flow."""
    
    def test_complete_crud_flow(self, client, valid_user_data):
        """Test complete CRUD flow: Create, Read, Update, Delete."""
        # Create
        create_response = client.post('/users',
                                     json=valid_user_data,
                                     content_type='application/json')
        assert create_response.status_code == 201
        user_id = create_response.json['id']
        
        # Read (single)
        get_response = client.get(f'/users/{user_id}')
        assert get_response.status_code == 200
        assert get_response.json['firstName'] == 'John'
        
        # Read (all)
        get_all_response = client.get('/users')
        assert get_all_response.status_code == 200
        assert len(get_all_response.json) >= 1
        
        # Update
        update_response = client.patch(f'/users/{user_id}',
                                      json={'firstName': 'Jane'},
                                      content_type='application/json')
        assert update_response.status_code == 200
        assert update_response.json['firstName'] == 'Jane'
        
        # Delete
        delete_response = client.delete(f'/users/{user_id}')
        assert delete_response.status_code == 204
        
        # Verify deletion
        final_get = client.get(f'/users/{user_id}')
        assert final_get.status_code == 404
