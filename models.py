from sqlalchemy import Integer, Boolean, Text, String, Column,ForeignKey
from database import Base
from sqlalchemy.orm import relationship
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, index= True, autoincrement= True, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    email= Column(String(100), unique=True,nullable=False)
    password= Column(Text,nullable= False)
    tasks= relationship('Task', back_populates='owner', cascade= 'all, delete-orphan')

class Task(Base):
    __tablename__ = 'tasks'
    id = Column(Integer,index=True, autoincrement= True, primary_key=True)
    title= Column(String(100), nullable= False)
    description = Column(Text, nullable= True)
    completed = Column(Boolean, default=False)
    priority= Column(Integer, default=1)
    user_id= Column(Integer, ForeignKey('users.id'))
    owner = relationship('User', back_populates='tasks')