from src.db import engine
from src.models import Base
from sqlalchemy import select
from sqlalchemy.orm import Session
from src.classifier import TEAM_BY_CATEGORY
from src.models import Category

Base.metadata.create_all(engine)

print("tables created")

with Session(engine) as session:
    for name, team in TEAM_BY_CATEGORY.items():
        existing = session.scalar(select(Category).where(Category.category == name))
        if existing is None:
            session.add(Category(category=name, team=team))
    session.commit()
print("categories seeded")