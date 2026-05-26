from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, desc
from ..database import get_db
from ..models import Message, User
from ..schemas import MessageCreate, MessageOut
from ..dependencies import get_current_user

router = APIRouter(prefix="/messages", tags=["messages"])

@router.get("/", response_model=list[MessageOut])
async def get_messages(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Получаем сообщения текущего пользователя
    query = select(Message).where(
        or_(
            Message.sender_id == current_user.id,
            Message.receiver_id == current_user.id
        )
    ).order_by(desc(Message.created_at)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    messages = result.scalars().all()
    
    # Формируем ответ
    out = []
    for msg in messages:
        sender = await db.get(User, msg.sender_id)
        receiver = await db.get(User, msg.receiver_id)
        
        out.append(MessageOut(
            id=msg.id,
            subject=msg.subject,
            text=msg.text,
            created_at=msg.created_at,
            is_read=msg.is_read,
            sender_id=msg.sender_id,
            sender_name=sender.full_name,
            receiver_id=msg.receiver_id,
            receiver_name=receiver.full_name
        ))
    
    return out

@router.post("/", response_model=MessageOut)
async def send_message(
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Проверяем существование получателя
    receiver = await db.get(User, message_data.receiver_id)
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver not found")
    
    # Создаем сообщение
    db_message = Message(
        subject=message_data.subject,
        text=message_data.text,
        sender_id=current_user.id,
        receiver_id=message_data.receiver_id
    )
    db.add(db_message)
    await db.commit()
    await db.refresh(db_message)
    
    return MessageOut(
        id=db_message.id,
        subject=db_message.subject,
        text=db_message.text,
        created_at=db_message.created_at,
        is_read=db_message.is_read,
        sender_id=current_user.id,
        sender_name=current_user.full_name,
        receiver_id=receiver.id,
        receiver_name=receiver.full_name
    )

@router.put("/{message_id}/read")
async def mark_as_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Отмечаем сообщение как прочитанное
    message = await db.get(Message, message_id)
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    if message.receiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your message")
    
    message.is_read = True
    await db.commit()
    
    return {"status": "marked as read"}