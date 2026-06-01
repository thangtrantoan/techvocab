from datetime import datetime

from pydantic import BaseModel


class ArticleCreate(BaseModel):
    title: str
    content: str
    source_url: str = ""
    category: str = "general"
    difficulty: int = 1


class ArticleOut(BaseModel):
    id: int
    title: str
    content: str
    source_url: str
    category: str
    difficulty: int
    created_at: datetime

    model_config = {"from_attributes": True}
