from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Model


router = APIRouter(
    prefix="/models",
    tags=["Models"]
)


@router.get("")
def get_models(
    db: Session = Depends(get_db)
):
    models = (
        db.query(Model)
        .order_by(Model.name)
        .all()
    )

    return [
        {
            "id": model.id,
            "name": model.name,
            "provider": model.provider
        }
        for model in models
    ]