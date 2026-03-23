from pydantic import BaseModel, ConfigDict
import datetime

class PortfolioItemBase(BaseModel):
    symbol: str
    quantity: float
    purchase_price: float

class PortfolioItemCreate(PortfolioItemBase):
    pass

class PortfolioItem(PortfolioItemBase):
    id: int
    purchase_date: datetime.datetime

    model_config = ConfigDict(from_attributes=True)
