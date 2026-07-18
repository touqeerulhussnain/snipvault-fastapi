from pydantic import BaseModel,Field,field_validator,model_validator
from typing import Optional
from enums.enums import LanguageEnum, TagEnum
from model.database_models import Base
from sqlalchemy import Column, Row, Integer, String, DateTime

class Address(BaseModel):
    city: str
    country: str
    
    
class User(BaseModel):
    id:int = Field(...)
    name: str ="user"
    role: str = "user"
    password: str = Field(...)
    age: int = 18
    address: Address
    


class   Snippet(BaseModel):
    # id: int = Field(..., gt=0)
    title: str = Field(..., max_length=30, min_length=1)
    @field_validator('title')
    @classmethod
    def validate_title(cls, value:str):
        if value.lower() == "test":
            raise ValueError("test is not allowed")
        return value #must return 
    
    @model_validator(mode="after")
    def validate_tags(self):
        if( self.language.value.lower()=="python"):
            for i in self.tags:
                if(i.value.lower()=="java"):
                    raise ValueError("Tag can not be java with python language")
        return self #must return 
    
    code: Optional[str] = None 
    language:LanguageEnum = Field(..., )
    tags :list[TagEnum] = Field(..., )
    


class LoginRequest(BaseModel):
    user_id: int
    password: str