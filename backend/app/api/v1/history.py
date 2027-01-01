from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.history import HistoryCreate, HistoryCreated, HistoryList
from app.services import history_service

router = APIRouter(tags=["history"])


@router.post("/history", response_model=HistoryCreated, status_code=201)
def create_history(
    data: HistoryCreate, x_client_id: UUID = Header(), db: Session = Depends(get_db)
):
    return history_service.create(db, x_client_id, data).__dict__


@router.get("/history", response_model=HistoryList)
def list_history(
    x_client_id: UUID = Header(),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0, le=1_000_000),
    db: Session = Depends(get_db),
):
    return history_service.list_history(db, x_client_id, limit, offset)
