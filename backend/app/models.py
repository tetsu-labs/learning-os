from typing import Literal
from pydantic import BaseModel, Field

class ChoiceIn(BaseModel):
    id: str
    text: str

class QuestionIn(BaseModel):
    id: str
    certification_id: str = Field(alias="certificationId")
    source: str
    stem: str
    choices: list[ChoiceIn] = []
    correct_choice_ids: list[str] = Field(default_factory=list, alias="correctChoiceIds")
    explanation: str = ""
    domain_ids: list[str] = Field(default_factory=list, alias="domainIds")
    keyword_ids: list[str] = Field(default_factory=list, alias="keywordIds")
    knowledge_node_ids: list[str] = Field(default_factory=list, alias="knowledgeNodeIds")
    model_config = {"populate_by_name": True}

class AnswerLogIn(BaseModel):
    id: str
    question_id: str = Field(alias="questionId")
    certification_id: str = Field(alias="certificationId")
    selected_choice_ids: list[str] = Field(default_factory=list, alias="selectedChoiceIds")
    is_correct: bool = Field(alias="isCorrect")
    answered_at: int = Field(alias="answeredAt")
    elapsed_ms: int | None = Field(default=None, alias="elapsedMs")
    confidence: int | None = None
    model_config = {"populate_by_name": True}

class LearningBundle(BaseModel):
    questions: list[QuestionIn] = []
    answer_logs: list[AnswerLogIn] = Field(default_factory=list, alias="answerLogs")
    model_config = {"populate_by_name": True}

class WeaknessScore(BaseModel):
    target_type: Literal["domain", "keyword", "knowledgeNode"]
    target_id: str
    attempts: int
    errors: int
    error_rate: float
    confidence_penalty: float
    time_penalty: float
    weakness_score: float

class PatternResult(BaseModel):
    question_id: str
    labels: list[str]

class ReviewItem(BaseModel):
    target_id: str
    priority: float
    reason: str
