from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
import models
import schemas
import analysis

router = APIRouter(
    prefix="/portfolio",
    tags=["portfolio"]
)

@router.get("/", response_model=List[schemas.PortfolioItem])
def read_portfolio(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = db.query(models.PortfolioItem).offset(skip).limit(limit).all()
    return items

@router.post("/", response_model=schemas.PortfolioItem)
def create_portfolio_item(item: schemas.PortfolioItemCreate, db: Session = Depends(get_db)):
    db_item = models.PortfolioItem(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.delete("/{item_id}")
def delete_portfolio_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(models.PortfolioItem).filter(models.PortfolioItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(db_item)
    db.commit()
    return {"ok": True}

@router.get("/analyze")
def analyze_portfolio(db: Session = Depends(get_db)):
    # Analiza todas las acciones guardadas en el portafolio
    items = db.query(models.PortfolioItem).all()
    results = []
    
    unique_symbols = set([item.symbol for item in items])
    for symbol in unique_symbols:
        res = analysis.analyze_stock(symbol)
        if res:
            results.append(res)
            
    return results
