from pydantic import BaseModel , Field, field_validator, EmailStr, model_validator

class UserCreate(BaseModel):
    username : str = Field(min_length=3, max_length=50)
    email : EmailStr
    password : str= Field(min_length= 6)
    
    @field_validator('username')
    @classmethod
    def clean_username(cls, value):
        stripped_username = value.strip()
        if not stripped_username:
            raise ValueError('Username cannot be empty')
        if ' ' in stripped_username:
            raise ValueError('Username cannot include whitespace')
        return stripped_username
    
class UserResponse(BaseModel):
    id:int
    username:str
    email:str
    class Config:
        from_attributes = True


    
class TaskCreate(BaseModel):
    title:str = Field(min_length=1, max_length=100)
    description : str | None = Field(max_length=500)
    priority: int = Field(ge=1,le=5,default=1)
    
    @field_validator('title')
    @classmethod
    def trim_title(cls, value):
        stripped_title = value.strip()
        if not stripped_title:
            raise ValueError('Title cannot be empty')
        return stripped_title
    
    @field_validator('description')
    @classmethod
    def trim_description(cls, value):
        if value is None:
            return None
        stripped_description = value.strip()
        if not stripped_description:
            return None
        return stripped_description
    
    @model_validator(mode='after')
    def check_priority_description(self):  
        if self.priority == 5:
            if not self.description:  
                raise ValueError('Priority 5 (urgent) requires a description')
        return self  
    
    
    
    
class TaskResponse(BaseModel):
    id:int
    title:str
    description : str | None
    completed : bool
    priority: int
    user_id : int
    class Config:
        from_attributes = True
    