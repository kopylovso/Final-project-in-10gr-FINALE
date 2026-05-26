from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime
from ..database import get_db
from ..models import Event, User
from ..schemas import EventCreate, EventOut
from ..dependencies import get_current_teacher_or_admin, get_current_user

router = APIRouter(prefix="/events", tags=["events"])

@router.get("/", response_model=list[EventOut])
async def get_events(
    start_date: datetime = None,
    end_date: datetime = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    # Фильтрация по датам
    query = select(Event)
    if start_date:
        query = query.where(Event.date >= start_date)
    if end_date:
        query = query.where(Event.date <= end_date)
    
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    events = result.scalars().all()
    
    return events

@router.post("/", response_model=EventOut)
async def create_event(
    event_data: EventCreate,
    current_user: User = Depends(get_current_teacher_or_admin),
    db: AsyncSession = Depends(get_db)
):
    # Создание мероприятия (только для учителей и админов)
    db_event = Event(
        title=event_data.title,
        description=event_data.description,
        date=event_data.date,
        author_id=current_user.id
    )
    db.add(db_event)
    await db.commit()
    await db.refresh(db_event)
    
    return db_event

@router.delete("/{event_id}")
async def delete_event(
    event_id: int,
    current_user: User = Depends(get_current_teacher_or_admin),
    db: AsyncSession = Depends(get_db)
):
    # Удаление мероприятия
    event = await db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    await db.delete(event)
    await db.commit()
    return {"status": "deleted"}