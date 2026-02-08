from fastapi import FastAPI, BackgroundTasks,Depends, HTTPException, status
from sqlalchemy.orm import Session
import models
import database
import schemas
import time
import dependencies
from fastapi.responses import Response
from database import get_db 
app = FastAPI()

# database.Base.metadata.create_all(bind= database.engine)


def send_welcome_email(username, email):
    # time.sleep(2)
    print(f'Sending welcome email to {email} for user {username}')

@app.post('/users', response_model= schemas.UserResponse)
def create_new_user(userinfo:schemas.UserCreate, background_task : BackgroundTasks, db:Session=Depends(get_db)):
    existing_user= db.query(models.User).filter((models.User.username == userinfo.username) | (models.User.email == userinfo.email) ).first()
    if existing_user:
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST , detail="Username or email already exists")
    db_user = models.User(**userinfo.model_dump())
    db.add(db_user)
    db.commit()
    background_task.add_task(send_welcome_email, userinfo.username, userinfo.email)
    db.refresh(db_user)
    return db_user

@app.post('/tasks',response_model=schemas.TaskResponse)
def create_task(task_data:schemas.TaskCreate, current_user:models.User=Depends(dependencies.get_current_user),db:Session=Depends(get_db)):
    new_task = models.Task(user_id = current_user.id, **task_data.model_dump())
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@app.get('/tasks',response_model=list[schemas.TaskResponse])
def get_all_tasks(current_user:models.User =Depends(dependencies.get_current_user),db:Session=Depends(get_db)):
    task_lists = db.query(models.Task).filter(models.Task.user_id == current_user.id).all()
    return task_lists

@app.put('/tasks/{task_id}', response_model=schemas.TaskResponse)
def update_task(task_id:int,new_task:schemas.TaskCreate, current_user:models.User=Depends(dependencies.get_current_user),db:Session=Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail="Task not found")
    task.title = new_task.title
    task.description = new_task.description
    task.priority = new_task.priority
    db.commit()
    db.refresh(task)
    return task

@app.delete('/tasks/{task_id}',status_code=204)
def delete_task(task_id : int, current_user:models.User=Depends(dependencies.get_current_user),db:Session=Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail="Task not found")
    db.delete(task)
    db.commit()
    return Response(status_code=204)