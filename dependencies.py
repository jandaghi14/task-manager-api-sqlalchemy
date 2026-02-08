from fastapi import Depends, HTTPException,status, Query,Header
from sqlalchemy.orm import Session
import models
from database import SessionLocal, get_db  

def simple_check_token(token:str=Header(None)):
    if token != 'secret-token':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return token


        
def get_current_user(user_id:int=Query(...),token=Depends(simple_check_token),db:Session=Depends(get_db) ):
    user_obj= db.query(models.User).filter(models.User.id == user_id).first()
    if user_obj is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail='User not found')
    return user_obj