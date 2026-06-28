"""
SQLAlchemy ORM 模型 — matches 表
字段严格对应前端 JavaScript 中的 match 对象。
"""

from sqlalchemy import Column, String
from database import Base


class Match(Base):
    __tablename__ = "matches"

    id = Column(String, primary_key=True, index=True)
    stage = Column(String, nullable=False)          # R32 / R16 / QF / SF / FINAL / BRONZE / CHAMPION
    t1 = Column(String, nullable=True)               # 队伍1 名称
    t2 = Column(String, nullable=True)               # 队伍2 名称
    winner = Column(String, nullable=True)           # 胜者名称（等于 t1 或 t2）
    next_id = Column(String, nullable=True)          # 下一场比赛 ID（胜者晋级目标）
    next_slot = Column(String, nullable=True)        # 晋级到下一场的 t1 或 t2 位置
    loser_next_id = Column(String, nullable=True)    # 败者去向比赛 ID（仅半决赛用）
    loser_slot = Column(String, nullable=True)       # 败者去到目标比赛的 t1 或 t2 位置
