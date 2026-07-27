from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Query
from fastapi import Query as FastAPIQuery

class PaginationParams:
    def __init__(
        self,
        skip: int = FastAPIQuery(0, ge=0),
        limit: int = FastAPIQuery(20, ge=1, le=100),
        order_by: Optional[str] = FastAPIQuery(None),
        order_dir: str = FastAPIQuery("desc"),
    ):
        self.skip = skip
        self.limit = limit
        self.order_by = order_by
        self.order_dir = order_dir

class PaginatedResponse:
    def __init__(self, items: List[Any], total: int, skip: int, limit: int):
        self.items = items
        self.total = total
        self.skip = skip
        self.limit = limit
        self.has_more = (skip + limit) < total
        self.next_page = skip + limit if self.has_more else None

def paginate_query(query: Query, params: PaginationParams):
    """Query'ye pagination uygula"""
    if params.order_by:
        if hasattr(query.column_descriptions[0]['expr'], params.order_by):
            order_column = getattr(query.column_descriptions[0]['expr'], params.order_by)
            if params.order_dir == "desc":
                query = query.order_by(order_column.desc())
            else:
                query = query.order_by(order_column.asc())
    else:
        # Varsayılan olarak id'ye göre sırala
        query = query.order_by(query.column_descriptions[0]['expr'].id.desc())
    
    return query.offset(params.skip).limit(params.limit)
