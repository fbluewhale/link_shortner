"""Simple DB initialization script.

This creates all tables declared on the SQLAlchemy declarative base.
Run with: .venv/bin/python scripts/init_db.py
"""
from src.extensions import get_engine
from src.models.base import Base
import importlib


def init_db():
    importlib.import_module("src.models.links.sql_models")

    engine = get_engine()
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Done")


if __name__ == "__main__":
    init_db()
