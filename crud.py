"""
核心业务逻辑：级联更新、递归清空下游、重置、初始化

级联规则（与前端 index.html 中 selectWinner/clearDownstream 完全一致）：
1. 更新当前比赛 winner
2. 胜者晋级：填入下一场比赛对应槽位，然后递归清空下游所有 winner
3. 败者掉落（仅 SF）：败者填入季军赛对应槽位，清空季军赛 winner
4. 决赛特殊：m31 胜者同步写入 champion.t1
"""

from models import Match


# ── 9 列布局（与前端 layoutConfig 完全一致） ─────────────────────────
TREE_LAYOUT: list[list[str]] = [
    ["m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8"],            # 0: 左 32 强
    ["m17", "m18", "m19", "m20"],                                  # 1: 左 16 强
    ["m25", "m26"],                                                 # 2: 左 8 强
    ["m29"],                                                        # 3: 左半决赛
    ["champion", "m31", "m_bronze"],                                # 4: 中心列
    ["m30"],                                                        # 5: 右半决赛
    ["m27", "m28"],                                                 # 6: 右 8 强
    ["m21", "m22", "m23", "m24"],                                   # 7: 右 16 强
    ["m9", "m10", "m11", "m12", "m13", "m14", "m15", "m16"],       # 8: 右 32 强
]


def _clear_downstream(db, match_id: str) -> None:
    """
    递归清空下游所有比赛的 winner，并同步置空下一级槽位。
    逻辑对应前端 clearDownstream()。
    """
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        return

    # 1. 清空当前比赛胜者
    match.winner = None

    # 2. 胜者晋级方向：清空下一场对应槽位，继续递归
    if match.next_id:
        next_match = db.query(Match).filter(Match.id == match.next_id).first()
        if next_match:
            setattr(next_match, match.next_slot, None)
            _clear_downstream(db, match.next_id)

    # 3. 败者方向（仅 SF 有 loser_next_id）：清空季军赛对应槽位及 winner
    if match.loser_next_id:
        loser_match = db.query(Match).filter(Match.id == match.loser_next_id).first()
        if loser_match:
            setattr(loser_match, match.loser_slot, None)
            loser_match.winner = None


def cascade_winner_update(db, match_id: str, winner_name: str) -> Match | None:
    """
    更新某场比赛的胜者，并自动执行级联更新。
    返回更新后的 Match 对象，失败返回 None。

    级联步骤：
    - 设置当前比赛 winner
    - 胜者晋级到 next_id，递归清空下游
    - 败者掉落到 loser_next_id（仅 SF）
    - 决赛胜者同步到 champion
    """
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        return None

    # 校验 winner 必须是参赛队伍之一
    if winner_name not in (match.t1, match.t2):
        return None

    # 如果 winner 没变，直接返回（幂等）
    if match.winner == winner_name:
        return match

    match.winner = winner_name

    # ── 胜者晋级 ──────────────────────────────────────
    if match.next_id:
        next_match = db.query(Match).filter(Match.id == match.next_id).first()
        if next_match:
            # 将胜者填入下一场比赛的对应槽位
            setattr(next_match, match.next_slot, winner_name)
            # 递归清空下游
            _clear_downstream(db, match.next_id)

    # ── 败者掉落（仅半决赛 m29 / m30） ──────────────────
    if match.loser_next_id:
        loser = match.t2 if winner_name == match.t1 else match.t1
        loser_match = db.query(Match).filter(Match.id == match.loser_next_id).first()
        if loser_match and loser:
            setattr(loser_match, match.loser_slot, loser)
            loser_match.winner = None

    # ── 决赛胜者 → 冠军展示 ─────────────────────────────
    if match_id == "m31":
        champion = db.query(Match).filter(Match.id == "champion").first()
        if champion:
            champion.t1 = winner_name

    db.commit()
    db.refresh(match)
    return match


def get_all_matches(db) -> list[Match]:
    """获取所有比赛数据（完整字段）。"""
    return db.query(Match).all()


def get_match_tree(db) -> list[list[dict]]:
    """
    按 9 列树状布局分组返回比赛数据，供前端渲染。
    每列内的比赛顺序与 TREE_LAYOUT 一致。
    """
    # 先查出所有数据，放入字典便于按 ID 取用
    all_matches = db.query(Match).all()
    match_map: dict[str, Match] = {m.id: m for m in all_matches}

    result = []
    for column_ids in TREE_LAYOUT:
        column_data = []
        for mid in column_ids:
            m = match_map.get(mid)
            if m:
                column_data.append({
                    "id": m.id,
                    "stage": m.stage,
                    "t1": m.t1,
                    "t2": m.t2,
                    "winner": m.winner,
                    "next_id": m.next_id,
                    "next_slot": m.next_slot,
                    "loser_next_id": m.loser_next_id,
                    "loser_slot": m.loser_slot,
                })
        result.append(column_data)
    return result


def reset_all_predictions(db) -> int:
    """
    重置所有预测：清空 winner，非 R32 比赛清空 t1/t2。
    返回受影响的记录数。
    """
    r32_ids = {f"m{i}" for i in range(1, 17)}  # m1 ~ m16

    affected = 0
    matches = db.query(Match).all()
    for m in matches:
        m.winner = None
        affected += 1
        if m.id not in r32_ids:
            m.t1 = None
            m.t2 = None

    db.commit()
    return affected
