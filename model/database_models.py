from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy import Column, Row, Integer, String, DateTime,ForeignKey, Table
from datetime import datetime
from pydantic import BaseModel,ConfigDict
class Base(DeclarativeBase):
    pass

snippet_tags = Table(
    "snippet_tags",
    Base.metadata,
    Column("snippet_id", ForeignKey("Snippet.id"), primary_key=True),
    Column("tag_id", ForeignKey("Tags.id"), primary_key=True),
    
)
class User(Base):
    __tablename__ = "User"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, default=18)
    password= Column(String, nullable=False)
    role= Column(String, default="user")
    create_at= Column(DateTime, default=datetime.utcnow)
    address = relationship(
        "Address", back_populates="user",
        cascade="all, delete-orphan",
        uselist=False,
    )
    snippets= relationship(
        "Snippet", cascade="all, delete-orphan", back_populates="user"
    )
    


class Address(Base):
    __tablename__ = "address"
    id = Column(Integer,primary_key=True)
    userId = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"), nullable=False,)
    city = Column(String, default="faisalabad")
    country = Column(String, default="Pakistan")
    user = relationship("User",back_populates= "address")
    
    


class Snippet(Base):
     __tablename__ = "Snippet"
     id = Column(Integer,primary_key=True )
     userId = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"),nullable=False)
     title = Column(String, default="title")
     code= Column(String, )
     language = Column(String, )
     tags = relationship("Tag",secondary=snippet_tags, back_populates="snippets")
     user=relationship("User",back_populates="snippets" )
     
     

class Tag(Base):
    __tablename__ = "Tags"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    snippets= relationship("Snippet",secondary=snippet_tags, back_populates="tags",)

