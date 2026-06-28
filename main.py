"""
FastAPI 入口 — 世界杯淘汰赛预测后端

启动命令：uvicorn main:app --reload --host 0.0.0.0 --port 8000

路由：
  GET  /api/matches          获取所有比赛
  GET  /api/matches/tree     获取树状布局数据（9 列）
  PUT  /api/matches/{id}     更新胜者（触发级联）
  POST /api/reset            重置所有预测
  GET  /api/init             初始化 / 重建种子数据
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pathlib import Path
from sqlalchemy.orm import Session

from database import engine, get_db, Base
from models import Match
from schemas import MatchUpdate, MatchOut, ApiResponse
from seed import seed_database
import crud


# ── 应用生命周期：启动时自动建表 & 填充种子数据 ──────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    # 使用一个临时 session 完成初始化
    from database import SessionLocal
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(title="World Cup Bracket API", lifespan=lifespan)

# ── CORS 中间件（允许任意来源，方便开发调试） ─────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── 统一异常处理：将 HTTPException 也包装为 {code, message, data} ──
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": exc.detail, "data": None},
    )


# ── 辅助：统一成功响应 ────────────────────────────────────────────
def ok(data: object = None, message: str = "success") -> dict:
    return {"code": 200, "message": message, "data": data}


# ═══════════════════════════════════════════════════════════════════
#  路由
# ═══════════════════════════════════════════════════════════════════

INDEX_PATH = Path(__file__).parent / "index.html"


@app.get("/", response_class=HTMLResponse)
def serve_index():
    """返回前端页面。"""
    return INDEX_PATH.read_text(encoding="utf-8")


@app.get("/api/matches")
def get_matches(db: Session = Depends(get_db)):
    """返回所有比赛数据（完整字段列表）。"""
    matches = crud.get_all_matches(db)
    data = [MatchOut.model_validate(m).model_dump() for m in matches]
    return ok(data)


@app.get("/api/matches/tree")
def get_tree(db: Session = Depends(get_db)):
    """返回按 9 列树状布局分组的比赛数据。"""
    tree = crud.get_match_tree(db)
    return ok(tree)


@app.put("/api/matches/{match_id}")
def update_winner(match_id: str, body: MatchUpdate, db: Session = Depends(get_db)):
    """
    更新某场比赛的胜者，自动触发级联更新：
    - 胜者晋级到下一场比赛对应槽位
    - 递归清空下游所有胜者
    - 半决赛败者掉落到季军赛
    - 决赛胜者同步到冠军展示
    """
    updated = crud.cascade_winner_update(db, match_id, body.winner)
    if updated is None:
        # 区分两种失败：比赛不存在 vs winner 不合法
        match = db.query(Match).filter(Match.id == match_id).first()
        if match is None:
            raise HTTPException(status_code=404, detail=f"比赛 {match_id} 不存在")
        raise HTTPException(
            status_code=400,
            detail=f"'{body.winner}' 不是 {match_id} 的有效参赛队伍 (t1='{match.t1}', t2='{match.t2}')",
        )
    return ok(MatchOut.model_validate(updated).model_dump(), "更新成功")


@app.post("/api/reset")
def reset_all(db: Session = Depends(get_db)):
    """重置所有预测：清空 winner，非 32 强比赛清空 t1/t2。"""
    count = crud.reset_all_predictions(db)
    return ok({"affected": count}, f"已重置 {count} 条记录")


@app.get("/api/init")
def init_database(db: Session = Depends(get_db), force: bool = False):
    """初始化 / 重建种子数据。已有数据时默认不覆盖，传 ?force=true 强制重建。"""
    seed_database(db, force=force)
    total = db.query(Match).count()
    return ok({"total_matches": total}, "初始化完成")
