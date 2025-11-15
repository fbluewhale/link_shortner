from typing import Optional, Dict, Any

from sqlalchemy.orm import Session

from src.models.links.models import Link
from src.models.logging.models import LinkView
from src.utilities.crud import CRUDBase


class CRUDLink(CRUDBase[Link, Dict[str, Any], Dict[str, Any]]):
    def get_by_shorten_link(self, db: Session, *, shorten_link: str) -> Optional[Link]:
        return db.query(self.model).filter(
            self.model.shorten_link == shorten_link,
            self.model.soft_delete == False
        ).first()


class CRUDLinkView(CRUDBase[LinkView, Dict[str, Any], Dict[str, Any]]):
    def get_by_link_id(self, db: Session, *, link_id: int) -> list[LinkView]:
        return db.query(self.model).filter(self.model.link_id == link_id).all()

    def count_by_link_id(self, db: Session, *, link_id: int) -> int:
        return db.query(self.model).filter(self.model.link_id == link_id).count()


link = CRUDLink(Link)
link_view = CRUDLinkView(LinkView)