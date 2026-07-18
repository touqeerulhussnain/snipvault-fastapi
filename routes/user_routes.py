

from fastapi import  Depends, HTTPException, Header,Body
from exceptions import NotAuthorizeException, ServerError, SnipVaultException, SomethingWentWrong, UserNotFound
from model.pydantic_models import User, Address
from jose import jwt
from auth import  create_jwt,authorize_jwt
from passlib.context import CryptContext
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import  AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database import get_db
from model.database_models import Address as db_Address, User as db_User
from model.response_model import UserResponse

user_routes = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")




def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)




def required_role(roles:list[str]):
    def check_role(current_user = Depends(authorize_jwt)):
        if(current_user["role"].lower() not in roles):
            raise NotAuthorizeException(user_details="User does not have the required role")
        return current_user 
            
    return check_role


def required_user(
    current_user = Depends(authorize_jwt)
):
    if(current_user["role"]=="user"):
        pass
    else:
        raise UserNotFound()
    

@user_routes.post("/")
async def create_user(user: User,   db: AsyncSession = Depends(get_db) ):
    try:
        password = str(user.password)
        if len(password.encode()) > 72:
            raise SomethingWentWrong(
                status_code=400,
                user_details="Password too long (bcrypt limit: 72 bytes)"
            )
        user.password = hash_password(password)
        db_address = db_Address(
            city=user.address.city,
            country= user.address.country
        )
        db_user = db_User(
            # id = user.id,
            name= user.name, 
            address = db_address,
            role= user.role,
            age = user.age,
            password = user.password
        )
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
        return {
        "message": f"Welcome {user.name}",
        "name": user.name,
        "is_adult": user.age >= 18,
        "city": user.address.city,
        "token": create_jwt(user.model_dump())
        }
    except SnipVaultException:
        raise 
    except Exception as e:
        print(e)
        raise ServerError() 

def required_admin(current_user = Depends(authorize_jwt)):
    if(current_user["role"]=="admin"):
        pass
    else:
        raise NotAuthorizeException()
    


@user_routes.post("/login")
async def login(user_id: int = Body(...), password: str = Body(...), db: AsyncSession=Depends(get_db)):
    try:
        print(password)
        result = await db.execute(
            select(db_User).where(db_User.id==user_id)
        )
        row =  result.scalar_one_or_none()

        if row.id == user_id:
                if verify_password(password, row.password):
                    token = create_jwt({
                        "id":row.id,
                        "role":row.role,
                        "name":row.name
                    })
                    return {
                        "message": "Login successful",
                        "user": {
                            "id": row.id,
                            "name": row.name,
                            "token": token,
                        }
                    }
                else:
                    raise UserNotFound()
    except SnipVaultException:
        print("SnipVaultException")
        raise 
    except Exception as e:
        print("Exception")
        print(e)
        raise ServerError()
    

@user_routes.get("/profile",  )
def get_current_user(current_user = Depends(required_role([ "admin","user"]))):
    return current_user

    

@user_routes.get("/", response_model=list[UserResponse])
async def get_users(current_user = Depends(authorize_jwt),db: AsyncSession = Depends(get_db) ):
    try:
        result=  await db.execute(
        select(db_User).options(
            selectinload(db_User.address)
        )
        )
        rows = result.scalars().all()
        print(rows[0].name)
        if(len(rows)==0):
            raise UserNotFound()
        
        return rows
    except SnipVaultException:
        raise 
    except Exception as e:
        print(e)
        raise ServerError()

@user_routes.get("/{user_id}",response_model=UserResponse)
async def get_user(user_id: int, 
                   admin = Depends(required_admin), 
                   db : AsyncSession= Depends(get_db)):
    try:
        result = await db.execute(
        select(db_User).where(db_User.id==user_id).options(
           selectinload(db_User.address)
        )
        )
        user = result.scalar_one_or_none()
        if(user is None):
            raise UserNotFound()
        return user
    except SnipVaultException:
        raise
    except Exception as e:
        print(e)
        raise ServerError()
    
    
@user_routes.put("/{user_id}")
async def update_user(user_id: int, user: User, db : AsyncSession= Depends(get_db),current_user = Depends(authorize_jwt),):
    try:
        
        result = await db.execute(
            select(db_User)
            .options(selectinload(db_User.address))
            .where(db_User.id == user_id)
        )
        existing_user = result.scalar_one_or_none()
        if existing_user is None:
            raise UserNotFound()
        existing_user.name = user.name
        existing_user.age = user.age
        existing_user.role = user.role
        if existing_user.address:
            existing_user.address.city = user.address.city
            existing_user.address.country = user.address.country
        await db.commit()
        await db.refresh(existing_user)
        return {
            "message": "User updated",
            "user": existing_user
        }
    except SnipVaultException:
        raise 
    except Exception as e:
        print(e)
        raise ServerError()

@user_routes.delete("/{user_id}")
async def delete_user(user_id: int,current_user = Depends(authorize_jwt), db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(
            select(db_User)
            .where(db_User.id == user_id)
            .options(
                selectinload(db_User.address),
                selectinload(db_User.snippets),
            )
        )
        existing_user = result.scalar_one_or_none()
        if existing_user is None:
            raise UserNotFound()

        if existing_user.address is not None:
            await db.delete(existing_user.address)

        for snippet in existing_user.snippets:
            await db.delete(snippet)

        await db.delete(existing_user)
        await db.commit()
        return {
            "message": "User deleted successfully",
            "user": existing_user
        }
    except SnipVaultException:
        raise
    except Exception as e:
        print(e)
        raise ServerError()