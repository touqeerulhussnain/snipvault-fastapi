from typing import Optional
from fastapi import HTTPException, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from enums.enums import LanguageEnum, TagEnum
from exceptions import NotAuthorizeException, ServerError, SnipNotFoundException, SnipVaultException, SomethingWentWrong, UserNotFound
from model.pydantic_models import Snippet
from sqlalchemy.ext.asyncio import  AsyncSession
from model.database_models import Snippet as db_Snippet, Tag as db_Tag
from fastapi import APIRouter, Depends
from database import get_db
from auth import authorize_jwt
from model.database_models import Tag
from model.response_model import SnippetResponse
from auth import authorize_jwt
from service.ai_service import explain_code


snippet_routes = APIRouter()


def log_snippet_created(user_id: int, snippet_title: str):
    # runs after the response is sent
    print(f"[LOG] User {user_id} created snippet: {snippet_title}")

@snippet_routes.get("/")
def read_root(db:AsyncSession = Depends(get_db)):
    return {"message": "Hello snippets FastAPI"}


@snippet_routes.get("/snippets/", response_model = list[SnippetResponse])
async def get_snippet( language: Optional[LanguageEnum] = None, tag: Optional[TagEnum] = None, db: AsyncSession = Depends(get_db), current_user = Depends(authorize_jwt)) -> list[Snippet] | dict:
    try:
        query = select(db_Snippet).options(
                selectinload(db_Snippet.tags)
            )
        if language is not None:
            query = query.where(db_Snippet.language == language.value)
        if tag is not None:
            query = query.where(
                db_Snippet.tags.any(
                    Tag.name == tag.value
                )
            )
        result = await db.execute(query)
        rows =  result.scalars().all()
        if(len(rows)==0):
            raise SnipNotFoundException()
        return rows
    except SnipVaultException :
        raise 
    except Exception as e:
       raise ServerError()


@snippet_routes.get("/snippets/own", response_model = list[SnippetResponse])
async def get_snippet( language: Optional[LanguageEnum] = None, tag: Optional[TagEnum] = None, db: AsyncSession = Depends(get_db), current_user = Depends(authorize_jwt)) -> list[Snippet] | dict:
    try:
        result =await db.execute(
            select(db_Snippet).where(db_Snippet.userId==current_user['id']).options(
                selectinload(db_Snippet.tags)
            )
        )
        # useless check 
        # if(result is None):
        #     raise SnipVaultException(status_code=404,user_details="Something went wrong", technical_details=f"Something went wrong while fetching snippets for user with id {current_user['id']}")
        rows =  result.scalars().all()
        if(len(rows)<=0):
            raise SnipNotFoundException()
        return rows
    except SnipVaultException :
        raise 
    except Exception as e:
        print(e)
        raise ServerError()
        




@snippet_routes.get("/snippets/{snippet_id}", response_model = list[SnippetResponse])
async def get_snippet(snippet_id: int, db: AsyncSession = Depends(get_db)) :
    try:
        query = select(db_Snippet).options(
                selectinload(db_Snippet.tags)
            )
        query = query.where(db_Snippet.id == snippet_id)
        result = await db.execute(query)
        rows =  result.scalars().all()
        if(len(rows)==0):
            raise SnipNotFoundException()
        return rows
    except SnipVaultException:
        raise 
    except Exception as e:
       print(e)
       raise ServerError()


@snippet_routes.put("/snippets/{snippet_id}")
async def update_snippet(snippet_id: int, snippet_data: Snippet, db: AsyncSession = Depends(get_db), current_user = Depends(authorize_jwt)):
    try:
        tag_objects = []
    
        result = await db.execute(
            select(db_Snippet).where(db_Snippet.id == snippet_id).options(selectinload(db_Snippet.tags))
        )
        db_snippet = result.scalar_one_or_none()
        if not db_snippet:
            raise SnipNotFoundException()
        
        if db_snippet.userId != current_user["id"]:
            raise NotAuthorizeException()
        for tag_enum in snippet_data.tags:
            tag = await db.scalar(
                select(Tag).where(Tag.name == tag_enum.value)
            )

            if tag is None:
                tag = Tag(name=tag_enum.value)
                db.add(tag)
                await db.flush() 

            tag_objects.append(tag)
        db_snippet.title = snippet_data.title
        db_snippet.code = snippet_data.code
        db_snippet.language = snippet_data.language.value
        db_snippet.tags = tag_objects

        await db.commit()
        await db.refresh(db_snippet)
        
        
        return db_snippet
    except SnipVaultException:
        raise 
    except Exception as e:
        print(e)
        raise ServerError()

@snippet_routes.post("/snippets")
async def create_snippet(snippet_data: Snippet,background_tasks: BackgroundTasks,db: AsyncSession = Depends(get_db),current_user = Depends(authorize_jwt)):
    try:
        tag_objects = []

        for tag_enum in snippet_data.tags:
            tag = await db.scalar(
                select(Tag).where(Tag.name == tag_enum.value)
            )

            if tag is None:
                tag = Tag(name=tag_enum.value)
                db.add(tag)
                await db.flush() 

            tag_objects.append(tag)

        db_snippet = db_Snippet(
                userId =current_user['id'],
                title =  snippet_data.title,
                code = snippet_data.code,
                language = snippet_data.language.value,
                tags = tag_objects,
            )
        db.add(db_snippet)
        await db.commit()
        await db.refresh(db_snippet)

        background_tasks.add_task(log_snippet_created,current_user['id'], snippet_data.title)
        return db_snippet
    except IntegrityError as e:
        await db.rollback()
        raise UserNotFound()    
    except SnipVaultException:
        raise 
    except Exception as e:
        print(e)
        raise ServerError()








@snippet_routes.delete("/snippets/{snippet_id}", )
async def delete_snippet(snippet_id:int,  db: AsyncSession = Depends(get_db), current_user = Depends(authorize_jwt)) -> list[Snippet] | dict:
    try:
        result =await db.execute(
            select(db_Snippet).where(db_Snippet.id==snippet_id)
        )
        rows =  result.scalar_one_or_none()
        if rows is None:
            raise SnipNotFoundException()
        if rows.userId != current_user["id"]:
            raise NotAuthorizeException()
   
        db.delete(rows)
        await db.commit()
        return {
            "message": "Snippet deleted successfully",
            
        }
    except SnipVaultException:
        raise 
    except Exception as e:
       print(e)
       raise SomethingWentWrong(status_code=404, detail="no item found")






@snippet_routes.post("/snippets/{snippet_id}/explain",)
async def get_snippet( snippet_id: int, db: AsyncSession = Depends(get_db), current_user = Depends(authorize_jwt)) -> list[Snippet] | dict:
    try:
        result = await db.execute(
            select(db_Snippet).where(db_Snippet.id == snippet_id).options(selectinload(db_Snippet.tags))
        )
        db_snippet = result.scalar_one_or_none()
        if not db_snippet:
            raise SnipNotFoundException()
        
        if db_snippet.userId != current_user["id"]:
            raise NotAuthorizeException()
        explanation = await explain_code(db_snippet.code, db_snippet.language)
        
        return {
            "snippet_id": db_snippet.id,
            "explanation": explanation
        }
    except SnipVaultException as e:
        print(e.technical_details)
        raise 
    except Exception as e:
       print(e)
       raise ServerError()