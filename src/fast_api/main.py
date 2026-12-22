from typing import Annotated

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .db import Post, create_db_and_tables, engine, get_db
from .schema import PostCreate

@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    await create_db_and_tables()
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(lifespan=lifespan)


@app.get("/posts")
async def get_all_posts(
    limit: Annotated[int | None, Query(gt=0)] = None,
    session: AsyncSession = Depends(get_db),
):
    posts = list((await session.scalars(select(Post).order_by(Post.id))).all())
    if limit is not None:
        posts = posts[:limit]
    return [
        {
            "id": post.id,
            "title": post.title,
            "content": post.content,
            "published": post.published,
        }
        for post in posts
    ]


@app.get("/posts/{id}")
async def get_post(id: int, session: AsyncSession = Depends(get_db)):
    post = await session.get(Post, id)
    if post is None:
        raise HTTPException(status_code=404, detail="post not found")
    return {
        "id": post.id,
        "title": post.title,
        "content": post.content,
        "published": post.published,
    }


@app.post("/posts", status_code=status.HTTP_201_CREATED)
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
    await session.refresh(new_post)
    return {
        "id": new_post.id,
        "title": new_post.title,
        "content": new_post.content,
        "published": new_post.published,
    }
