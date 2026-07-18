from pydantic import BaseModel, ConfigDict

class AddressResponse(BaseModel):
    city:str
    country:str
    model_config = ConfigDict(from_attributes=True)
    
class UserResponse(BaseModel):
    id: int
    name: str
    age: int
    role: str
    address:AddressResponse
    
    model_config = ConfigDict(from_attributes=True )

class TagResponse(BaseModel):
    id:int
    name: str
    model_config = ConfigDict(from_attributes=True)


class SnippetResponse(BaseModel):
    id:int
    userId: int
    title:str
    code:str
    language:str
    tags:list[TagResponse]
    model_config = ConfigDict(from_attributes=True)
    


# class TagResponse(BaseModel):
#     id:int
#     name: str
#     model_config = ConfigDict(from_attributes=True)    