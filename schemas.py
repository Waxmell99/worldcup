"""
Pydantic v2 请求/响应模型
"""

from pydantic import BaseModel, ConfigDict
from typing import Optional


class MatchUpdate(BaseModel):
    """PUT /api/matches/{match_id} 的请求体"""
    winner: str


class MatchOut(BaseModel):
    """单场比赛的响应格式"""
    id: str
    stage: str
    t1: Optional[str] = None
    t2: Optional[str] = None
    winner: Optional[str] = None
    next_id: Optional[str] = None
    next_slot: Optional[str] = None
    loser_next_id: Optional[str] = None
    loser_slot: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ApiResponse(BaseModel):
    """统一 API 响应外层"""
    code: int = 200
    message: str = "success"
    data: object = None
