from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from ..database import get_db
from ..models import Group, GroupMember, User, Post
from ..schemas import GroupCreate, GroupOut
from ..dependencies import get_current_user

router = APIRouter(prefix="/groups", tags=["groups"])

@router.get("/", response_model=list[GroupOut])
async def list_groups(
    search: str = Query(""),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    # Поиск групп
    query = select(Group)
    if search:
        query = query.where(Group.name.ilike(f"%{search}%"))
    
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    groups = result.scalars().all()
    
    # Подсчет участников
    out = []
    for group in groups:
        members_count = await db.execute(
            select(func.count(GroupMember.id)).where(GroupMember.group_id == group.id)
        )
        out.append(GroupOut(
            id=group.id,
            name=group.name,
            description=group.description,
            icon=group.icon,
            creator_id=group.creator_id,
            members_count=members_count.scalar(),
            created_at=group.created_at
        ))
    
    return out

@router.post("/", response_model=GroupOut)
async def create_group(
    group_data: GroupCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Проверка уникальности названия
    existing = await db.execute(select(Group).where(Group.name == group_data.name))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Group with this name already exists")
    
    # Создание группы
    db_group = Group(
        name=group_data.name,
        description=group_data.description,
        icon=group_data.icon,
        creator_id=current_user.id
    )
    db.add(db_group)
    await db.commit()
    await db.refresh(db_group)
    
    # Добавляем создателя в участники
    member = GroupMember(user_id=current_user.id, group_id=db_group.id)
    db.add(member)
    await db.commit()
    
    return GroupOut(
        id=db_group.id,
        name=db_group.name,
        description=db_group.description,
        icon=db_group.icon,
        creator_id=db_group.creator_id,
        members_count=1,
        created_at=db_group.created_at
    )

@router.post("/{group_id}/join")
async def join_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Проверяем, не состоит ли уже
    existing = await db.execute(select(GroupMember).where(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already member")
    
    # Добавляем участника
    member = GroupMember(user_id=current_user.id, group_id=group_id)
    db.add(member)
    await db.commit()
    return {"status": "joined"}

@router.post("/{group_id}/leave")
async def leave_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Находим членство
    result = await db.execute(select(GroupMember).where(
        GroupMember.group_id == group_id,
        GroupMember.user_id == current_user.id
    ))
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(status_code=400, detail="Not a member")
    
    await db.delete(member)
    await db.commit()
    return {"status": "left"}