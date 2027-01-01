from enum import Enum
from typing import TypeVar,Generic
from pydantic import BaseModel

T = TypeVar("T")

class PageResponse(BaseModel,Generic[T]):
    items: list[T]
    page: int
    size: int
    total: int
    total_pages :int

class PostSortField(str,Enum):
    ID="id"
    TITLE= "title"

class SortOrder(str,Enum):
    ASC = "asc"
    DESC = "desc"