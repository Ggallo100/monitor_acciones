from sqlalchemy import Column, Integer, String, Float, DateTime
import datetime
from database import Base

class PortfolioItem(Base):
    __tablename__ = "portfolio"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True) # e.g. "AAPL"
    quantity = Column(Float)
    purchase_price = Column(Float)
    purchase_date = Column(DateTime, default=datetime.datetime.utcnow)
