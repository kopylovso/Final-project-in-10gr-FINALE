from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from ..database import get_db
from ..models import Comment, User, Post
from ..schemas import CommentCreate, CommentOut
from ..dependencies import get_current_user

router = APIRouter(prefix="/comments", tags=["comments"])

@router.get("/post/{post_id}", response_model=list[CommentOut])
async def get_post_comments(
    post_id: int,
    db: AsyncSession = Depends(get_db)
):
    # Получаем комментарии к посту
    query = select(Comment).where(Comment.post_id == post_id)
    result = await db.execute(query)
    comments = result.scalars().all()
    
    # Формируем ответ
    out = []
    for comment in comments:
        author = await db.get(User, comment.author_id)
        out.append(CommentOut(
            id=comment.id,
            content=comment.content,
            created_at=comment.created_at,
            author_id=comment.author_id,
            author_name=author.full_name,
            post_id=comment.post_id
        ))
    
    return out

@router.post("/", response_model=CommentOut)
async def create_comment(
    post_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Проверяем существование поста
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Создаем комментарий
    db_comment = Comment(
        content=comment_data.content,
        author_id=current_user.id,
        post_id=post_id
    )
    db.add(db_comment)
    await db.commit()
    await db.refresh(db_comment)
    
    return CommentOut(
        id=db_comment.id,
        content=db_comment.content,
        created_at=db_comment.created_at,
        author_id=current_user.id,
        author_name=current_user.full_name,
        post_id=post_id
    )

@router.delete("/{comment_id}")
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Находим комментарий
    comment = await db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    # Проверяем права (автор или админ)
    if comment.author_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    await db.delete(comment)
    await db.commit()
    return {"status": "deleted"}