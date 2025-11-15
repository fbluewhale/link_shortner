import logging
from functools import wraps
from datetime import datetime
from typing import Optional

from fastapi import HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from src.services.link_shortner import service as link_service

# Configure logging to file
logging.basicConfig(
    filename='logs/link_access.log',
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)

def log_link_access(func):
    @wraps(func)
    def wrapper(db, short_code, client_ip, *args, **kwargs):
        result = func(db, short_code, client_ip, *args, **kwargs)
        if result:
            logging.info(f"User {client_ip} accessed {short_code} -> {result.url}")
        return result
    return wrapper