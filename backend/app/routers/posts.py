from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from ..database import get_db
from ..models import Post, User, Like, Comment
from ..schemas import PostCreate, PostOut
from ..dependencies import get_current_user

router = APIRouter(prefix="/posts", tags=["posts"])

@router.get("/", response_model=list[PostOut])
async def get_posts(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Получаем посты с пагинацией
    query = select(Post).order_by(desc(Post.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    posts = result.scalars().all()
    
    # Формируем ответ с дополнительной информацией
    out = []
    for post in posts:
        # Получаем автора
        author = await db.get(User, post.author_id)
        
        # Считаем лайки
        likes_count = await db.execute(select(func.count(Like.id)).where(Like.post_id == post.id))
        
        # Считаем комментарии
        comments_count = await db.execute(select(func.count(Comment.id)).where(Comment.post_id == post.id))
        
        # Проверяем, лайкнул ли текущий пользователь
        liked = await db.execute(select(Like).where(
            Like.post_id == post.id, 
            Like.user_id == current_user.id
        ))
        
        out.append(PostOut(
            id=post.id,
            content=post.content,
            type=post.type,
            created_at=post.created_at,
            author_id=post.author_id,
            author_name=author.full_name,
            group_id=post.group_id,
            likes_count=likes_count.scalar(),
            comments_count=comments_count.scalar(),
            liked_by_me=liked.scalar_one_or_none() is not None
        ))
    
    return out

@router.post("/", response_model=PostOut)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Проверка прав для новостей
    if post_data.type == "news" and current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Only admin/teacher can post news")
    
    # Создание поста
    db_post = Post(
        content=post_data.content,
        type=post_data.type,
        author_id=current_user.id,
        group_id=post_data.group_id
    )
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    
    return PostOut(
        id=db_post.id,
        content=db_post.content,
        type=db_post.type,
        created_at=db_post.created_at,
        author_id=current_user.id,
        author_name=current_user.full_name,
        group_id=db_post.group_id,
        likes_count=0,
        comments_count=0,
        liked_by_me=False
    )

@router.post("/{post_id}/like")
async def like_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Проверяем, не лайкнул ли уже
    existing = await db.execute(select(Like).where(
        Like.post_id == post_id, 
        Like.user_id == current_user.id
    ))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already liked")
    
    # Добавляем лайк
    like = Like(post_id=post_id, user_id=current_user.id)
    db.add(like)
    await db.commit()
    return {"status": "liked"}

@router.delete("/{post_id}/like")
async def unlike_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Находим лайк
    result = await db.execute(select(Like).where(
        Like.post_id == post_id, 
        Like.user_id == current_user.id
    ))
    like = result.scalar_one_or_none()
    
    if like:
        await db.delete(like)
        await db.commit()
    
    return {"status": "unliked"}