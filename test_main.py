import pytest
import os
from fastapi.testclient import TestClient
from fastapi import Header
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db
import models

# Test database FILE (not in-memory)
TEST_DB_FILE = "test_tasks.db"
TEST_DATABASE_URL = f"sqlite:///./{TEST_DB_FILE}"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)

def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture()
def setup_test_db():
    # Remove old test database
    if os.path.exists(TEST_DB_FILE):
        os.remove(TEST_DB_FILE)
    
    # Create fresh tables
    Base.metadata.create_all(bind=test_engine)
    
    # Override dependency
    app.dependency_overrides[get_db] = override_get_db
    
    yield
    
    # Cleanup
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
    if os.path.exists(TEST_DB_FILE):
        os.remove(TEST_DB_FILE)

@pytest.fixture
def client(setup_test_db):
    return TestClient(app)

def test_create_new_user(client):
    response = client.post('/users', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': '123456'
    })
    assert response.status_code == 200
    data = response.json()
    assert data['username'] == 'testuser'
    assert data['email'] == 'test@example.com'
    assert 'password' not in data
    assert 'id' in data

def test_create_duplicate_user(client):
    response = client.post('/users', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': '123456'
    })
    assert response.status_code == 200
    response = client.post('/users', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': '123456'
    })
    assert response.status_code == 400
    assert response.json()['detail'] == "Username or email already exists"

def test_create_task_success(client):
    client.post('/users', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': '123456'
    })
    response = client.post('/tasks', headers={'token' : 'secret-token'},json={'title':'testtask','description': 'testdescription', 'priority':1},params={'user_id':1})
    assert response.status_code ==200
    assert response.json()['title'] == 'testtask'
    assert response.json()['description'] == 'testdescription'
    assert response.json()['priority'] == 1
    assert 'id' in response.json()
    assert response.json()['user_id'] == 1

def test_create_task_no_auth(client):
    client.post('/users', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': '123456'
    })
    response = client.post('/tasks',json={'title':'testtask','description': 'testdescription', 'priority':1},params={'user_id':1})
    assert response.status_code == 401
    data = response.json()
    assert data['detail'] == "Invalid token"

def test_get_tasks_returns_only_user_tasks(client):
    client.post('/users', json={
        'username': 'testuser1',
        'email': 'test1@example.com',
        'password': '123456'
    })
    client.post('/tasks', headers={'token' : 'secret-token'},json={'title':'testtask1','description': 'testdescription1', 'priority':1},params={'user_id':1})
    client.post('/tasks', headers={'token' : 'secret-token'},json={'title':'testtask2','description': 'testdescription2', 'priority':2},params={'user_id':1})
    
    client.post('/users', json={
        'username': 'testuser2',
        'email': 'test2@example.com',
        'password': '123456'
    })
    client.post('/tasks', headers={'token' : 'secret-token'},json={'title':'testtask3','description': 'testdescription3', 'priority':3},params={'user_id':2})
    response = client.get('/tasks',headers={'token' : 'secret-token'},params={'user_id':1} )
    assert response.status_code ==200
    assert len(response.json()) == 2
    assert response.json()[0]['title'] == 'testtask1'
    assert response.json()[1]['title'] == 'testtask2'
    
def test_update_task(client):
    client.post('/users', json={
        'username': 'testuser1',
        'email': 'test1@example.com',
        'password': '123456'
    })
    client.post('/tasks', headers={'token' : 'secret-token'},json={'title':'testtask1','description': 'testdescription1', 'priority':1},params={'user_id':1})
    response = client.put('/tasks/1', json={'title':'updatetitle','description': 'updatedesc', 'priority':2},headers={'token' : 'secret-token'},params={'user_id':1})
    assert response.status_code == 200  
    assert response.json()['title'] == 'updatetitle'
    assert response.json()['description'] == 'updatedesc'  
    assert response.json()['priority'] == 2  

def test_delete_task(client):
    client.post('/users', json={
        'username': 'testuser1',
        'email': 'test1@example.com',
        'password': '123456'
    })
    client.post('/tasks', headers={'token' : 'secret-token'},json={'title':'testtask1','description': 'testdescription1', 'priority':1},params={'user_id':1})
    response = client.get('/tasks',headers={'token' : 'secret-token'},params={'user_id':1} )
    assert response.status_code ==200
    assert len(response.json()) == 1
    assert response.json()[0]['title'] == 'testtask1'
    
    
    response=client.delete('/tasks/1',headers={'token' : 'secret-token'},params={'user_id':1})
    assert response.status_code == 204

    response = client.get('/tasks',headers={'token' : 'secret-token'},params={'user_id':1} )
    assert response.json() == []

def test_user_cannot_update_other_user_task(client):
    client.post('/users', json={
        'username': 'testuser1',
        'email': 'test1@example.com',
        'password': '123456'
    })
    client.post('/tasks', headers={'token' : 'secret-token'},json={'title':'testtask1','description': 'testdescription1', 'priority':1},params={'user_id':1})

    client.post('/users', json={
        'username': 'testuser2',
        'email': 'test2@example.com',
        'password': '123456'
    })

    response = client.put('/tasks/1', json={'title':'updatetitle','description': 'updatedesc', 'priority':2},headers={'token' : 'secret-token'},params={'user_id':2})
    assert response.status_code == 404
    assert response.json()['detail'] == 'Task not found'
    
def test_priority_5_requires_description(client):
    client.post('/users', json={
        'username': 'testuser1',
        'email': 'test1@example.com',
        'password': '123456'
    })
    response = client.post('/tasks', headers={'token': 'secret-token'}, json={'title':'testtask1','description': '', 'priority':5}, params={'user_id':1})
    
    assert response.status_code == 422
    response_text = str(response.json())
    assert "Priority 5" in response_text or "description" in response_text.lower()