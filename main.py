
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import FastAPI,Request
from exceptions import SnipVaultException
from routes.snippet_routes import snippet_routes 
from routes.user_routes import user_routes 
from fastapi.middleware.cors import CORSMiddleware
import config

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5000",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods = ["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Hello FastAPI"}

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, error: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation failed",
            "error": error.errors()
        }
    )
    
    

@app.exception_handler(SnipVaultException)
async def snip_vault_exception_handler(request: Request, error: SnipVaultException):
    return JSONResponse(
        status_code=error.status_code,
        content={
            "success": False,
            "status_code": error.status_code,
            "error_code": error.error_code,
            "user_detail": error.user_details,
            "technical_detail": error.technical_details,
        }
    )
    
app.include_router( snippet_routes, prefix="/snippets", tags=["Snippet"])
app.include_router(user_routes, prefix="/users",tags=["Users"])





# user = User(name= "Ali", age =25, address=Address(city="Karachi", country="Pakistan"))
# user2 = User( age =25, address=Address(city="Karachi", country="Pakistan"))

# @app.get("/users")
# def get_users():
#     return HTTPException(status_code=422, detail="Users not found. hehehehe")


# @app.get("/user")
# @app.get("/user")
# def get_user(name: str):
#     return {"name": name}

# @app.get("/user/{user_id}")
# def get_user(user_id: int):
#     return {"user_id": user_id}

# @app.get("/product/{product_id}")
# def get_product(product_id: int):
#     return {"product_id": product_id}

# @app.get("/product/{product_id}/reviews/{review_id}")
# def get_review(product_id: int, review_id: int):
#     return {"product_id": product_id, "review_id": review_id}

# @app.get("/item/{item_id}")
# def get_item(item_id: int):
#     return item_id

# @app.post("/user")
# def create_user(user: dict):
#     return user

# @app.post("/product")
# def create_product(product: dict):
#     return product

# @app.post("/user/create_user")
# def create_user(user: dict):
#     return {
#         "message": "User created ",
#         "user": user
#     }



# class User(BaseModel):
#     name: str
#     age: int
# class Address(BaseModel):
#     city: str
#     country: str

# @app.post("/user/create_validated_user")
# def create_validated_user(user: User):
#     return {
#         "message": "User created ",
#         "user": user
#     }


# @app.post("/user")
# def create_user(user: User):
#     print(type(user))
#     return {
#   "message": f"Welcome {user.name}",
#   "name": user.name,
#   "is_adult": user.age >= 18
# }



# users = [
#     ("Ali", 20),
#     ("Sara", 25),
#     ("Ahmed", 30)
# ]

# result = [{"name": name, "age": age} for name, age in users]
# print(result)

# def calculate(operation, *numbers):
#     if operation == "sum":
#         return sum(numbers)
#     elif operation == "mul":
#         result = 1
#         for num in numbers:
#             result *= num
#         return result
#     elif operation == "max":
#         return max(numbers)
#     else:
#         return "Invalid operation"
    

# print(calculate("sum", 1, 2, 3, 4))  # Output: 10
# print(calculate("mul", 1, 2, 3, 4))  # Output: 24
# print(calculate("max", 1, 2, 3, 4))

# def test(*args):
#     print(args)

# test("A", "B", "C")

# def show_user(**kwargs):
#     for key, value in kwargs.items():
#         print(f"{key}: {value}")

# show_user(name="Ali", age=20)

# data = {
#     "name": "Ali",
#     "age": 20
# }

# def show(name, age):
#     print(name, age)

# show(**data)



# class User:
#     def __init__(self, name, age):
#         self.name = name
#         self.age = age

#     def __str__(self):
#         return f"User(name={self.name}, age={self.age})"
    
#     @classmethod
#     def from_dict(cls, data):
#         return cls(name=data["name"], age=data["age"])
    
#     def from_dict_old(data):
#         return User(name=data["name"], age=data["age"])
    
#     def to_dict(self):
#         return {"name": self.name, "age": self.age}
    
#     @classmethod
#     def to_dict_old(cls, user):
#         return {"name": user.name, "age": user.age}
    


# user1:User = User.from_dict_old({"name": "Sara", "age": 25})
# # user1 = User.from_dict_old({"name": "Sara", "age": 25})
# print(user1.age)

# data = {"name": "Sara", "age": 25}

# class Address:
#     def __init__(self, city, country):
#         self.city = city
#         self.country = country

#     def to_dict(self):
#         return {
#             "city": self.city,
#             "country": self.country
#         }

#     @classmethod
#     def from_dict(cls, data):
#         return cls(
#             city=data["city"],
#             country=data["country"]
#         )
    

# class User:
#     def __init__(self, name, age, address):
#         self.name : str = name
#         self.age:int = age
#         self.address:Address = address

#     def to_dict(self):
#         if isinstance(self.address, dict):
#             address_data = self.address
#         else:
#             address_data = self.address.to_dict()

#         return {
#             "name": self.name,
#             "age": self.age,
#             "address": address_data
#         }
#     @classmethod
#     def from_dict(cls, data):
#         address_data:None= data["address"]
#         if(isinstance(address_data, dict)):
#             address_data = Address.from_dict(data["address"])
#         return cls(
#             name=data["name"],
#             age=data["age"],
#             address=address_data
#         )


# addr = Address("Karachi", "Pakistan")

# user = User("Ali", 25, addr)

# data = user.to_dict()

# print(json.dumps(data))





# # print(user.address)