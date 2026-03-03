from fastapi import FastAPI, Body, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from src.models.model import PostSchema, UserSchema, UserLoginSchema
from src.auth.auth_handler import signJWT,refresh_access_JWT,refresh_JWT
from src.auth.auth_bearer import JWTBearer

app = FastAPI()

# CORS для фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # для теста можно *, но лучше указать конкретный фронтенд
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# # Статика (html)
# app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to your example blog app!"}



posts = [
    {
        "id": 1,
        "title": "Dog",
        "content": "My dog's name is Rex..."
    }
]

users = []

@app.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to your example blog app!"}


@app.get("/posts", dependencies=[Depends(JWTBearer())], tags=["posts"])
async def get_posts() -> dict:
    return { "data": posts }


@app.get("/posts/{id}", tags=["posts"])
async def get_single_post(id: int) -> dict:
    if id > len(posts):
        return {
            "error": "No such post with the supplied ID."
        }

    for post in posts:
        if post["id"] == id:
            return {
                "data": post
            }


@app.post("/user/signup", tags=["user"])
async def create_user(user: UserSchema = Body(...)):
    users.append(user) # replace with db call
    return signJWT(user.email)

def check_user(data: UserLoginSchema):
    for user in users:
        if user.email == data.email and user.password == data.password:
            return True
    return False

@app.post("/user/login", tags=["user"])
async def user_login(user: UserLoginSchema = Body(...)):
    if check_user(user):
        return signJWT(user.email)
    return {
        "error": "Wrong login details!"
    }

@app.post("/posts", dependencies=[Depends(JWTBearer())], tags=["posts"])
async def add_post(post: PostSchema) -> dict:
    post.id = len(posts) + 1
    posts.append(post.dict())
    return {
        "data": "post added."
    }

@app.post("/refresh_access",tags=["token"])
async def refresh_access_token(token: str = Body(...)):
    new_token= refresh_access_JWT(token)
    return  new_token

@app.post("/refresh_token",tags=["token"])
async def refresh_refresh_token(token: str = Body(...)):
    new_token= refresh_JWT(token)
    return  new_token