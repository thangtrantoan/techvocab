from pydantic import BaseModel


class WordCreate(BaseModel):
    term: str
    definition: str
    example_sentence: str = ""
    category: str = "general"
    difficulty: int = 1


class WordOut(BaseModel):
    id: int
    term: str
    definition: str
    example_sentence: str
    category: str
    difficulty: int

    model_config = {"from_attributes": True}


class WordWithProgress(WordOut):
    repetitions: int = 0
    easiness_factor: float = 2.5
    interval_days: int = 1
    is_due: bool = False
