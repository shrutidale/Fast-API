from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .db import Post, SessionLocal, create_db_and_tables, engine, get_db
from .schema import PostCreate

INITIAL_POSTS = {
    1: {"title": "new post", "content": "testing"},
    2: {
        "title": "Getting Started with Python",
        "content": "Python is a beginner-friendly programming language used for web development, automation, data science, and AI.",
    },
    3: {
        "title": "Learning FastAPI",
        "content": "FastAPI is a modern Python framework for building high-performance REST APIs with automatic Swagger documentation.",
    },
    4: {
        "title": "Introduction to PostgreSQL",
        "content": "PostgreSQL is a powerful open-source relational database used to store, manage, and retrieve structured data.",
    },
    5: {
        "title": "My First API Project",
        "content": "Today I created my first REST API using Python and FastAPI. I learned how to create endpoints and handle JSON requests.",
    },
    6: {
        "title": "Understanding Async Python",
        "content": "Async programming allows Python applications to handle multiple operations efficiently without blocking the execution flow.",
    },
    7: {
        "title": "Building a Blog Application",
        "content": "A blog application allows users to create, update, delete, and view posts using CRUD operations.",
    },
    8: {
        "title": "Database Connection with FastAPI",
        "content": "Connecting FastAPI with a database makes it possible to store and retrieve application data dynamically.",
    },
    9: {
        "title": "My Learning Journey",
        "content": "I am currently learning Python, MySQL, PostgreSQL, and FastAPI to improve my backend development skills.",
    },
}


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    await create_db_and_tables()
    async with SessionLocal() as session:
        first_post_id = await session.scalar(select(Post.id).limit(1))
        if first_post_id is None:
            session.add_all(
                Post(id=post_id, **post)
                for post_id, post in INITIAL_POSTS.items()
            )
            await session.commit()
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(lifespan=lifespan)


@app.get("/posts")
async def get_all_posts(
    limit: int | None = None,
    session: AsyncSession = Depends(get_db),
):
    posts = (await session.scalars(select(Post).order_by(Post.id))).all()
    if limit:
        return [
            {"title": post.title, "content": post.content}
            for post in posts[:limit]
        ]
    return {
        post.id: {"title": post.title, "content": post.content}
        for post in posts
    }


@app.get("/posts/{id}")
async def get_post(id: int, session: AsyncSession = Depends(get_db)):
    post = await session.get(Post, id)
    if post is None:
        raise HTTPException(status_code=404, detail="post not found")
    return {"title": post.title, "content": post.content}


@app.post("/posts")
async def create_post(
    post: PostCreate,
    session: AsyncSession = Depends(get_db),
):
    new_post = Post(
        title=post.title,
        content=post.content,
        published=post.published,
    )
    session.add(new_post)
    await session.commit()
    return {"title": new_post.title, "content": new_post.content}