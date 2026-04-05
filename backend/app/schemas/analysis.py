from datetime import datetime

from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    symbols: list[str] = Field(min_length=1)
    question: str
    use_external_search: bool = True


class RetrievalSlice(BaseModel):
    source: str
    summary: str
    evidence: list[str]
    score: float = 0.0
    tags: list[str] = Field(default_factory=list)


class AgentOutput(BaseModel):
    agent: str
    conclusion: str
    confidence: float
    references: list[str]


class QuestionProfile(BaseModel):
    intent: str
    market_scope: str
    horizon: str
    style: str
    tasks: list[str]


class ModelRoute(BaseModel):
    role: str
    provider: str
    model: str
    reasoning_depth: str
    rationale: str


class DebateRound(BaseModel):
    round_id: int
    bull_case: str
    bear_case: str
    moderator_note: str


class LoopCheck(BaseModel):
    iteration: int
    focus: str
    drift_score: float
    action: str


class ExecutionPlan(BaseModel):
    action: str
    target_position: str
    entry_rules: list[str]
    exit_rules: list[str]
    watch_items: list[str]


class SymbolAnalysis(BaseModel):
    symbol: str
    summary: str
    recommendation: str
    confidence: float
    risks: list[str]
    data_quality: float
    question_profile: QuestionProfile
    model_routes: list[ModelRoute]
    debate_rounds: list[DebateRound]
    loop_checks: list[LoopCheck]
    execution_plan: ExecutionPlan
    agent_outputs: list[AgentOutput]
    retrievals: list[RetrievalSlice]


class AnalysisResponse(BaseModel):
    request_id: str
    status: str
    summary: str
    recommendation: str
    risks: list[str]
    question_profile: QuestionProfile
    model_routes: list[ModelRoute]
    symbol_analyses: list[SymbolAnalysis]
    agent_outputs: list[AgentOutput]
    retrievals: list[RetrievalSlice]
    generated_at: datetime
