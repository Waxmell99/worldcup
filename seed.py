"""
种子数据 — 32 场初始对阵 + 后续空节点 + 完整的 next/loser 连线关系

所有对阵和连线关系严格对应前端 index.html 中的 matches 对象。
"""

from models import Match


# 完整种子数据列表（按比赛 ID 排序，便于阅读）
SEED_MATCHES: list[dict] = [
    # ========================
    # 左半区 32强 (R32) — 初始队伍已知
    # ========================
    {"id": "m1",  "stage": "R32", "t1": "德国",     "t2": "巴拉圭",   "next_id": "m17", "next_slot": "t1"},
    {"id": "m2",  "stage": "R32", "t1": "法国",     "t2": "瑞典",     "next_id": "m17", "next_slot": "t2"},
    {"id": "m3",  "stage": "R32", "t1": "南非",     "t2": "加拿大",   "next_id": "m18", "next_slot": "t1"},
    {"id": "m4",  "stage": "R32", "t1": "荷兰",     "t2": "摩洛哥",   "next_id": "m18", "next_slot": "t2"},
    {"id": "m5",  "stage": "R32", "t1": "葡萄牙",   "t2": "克罗地亚", "next_id": "m19", "next_slot": "t1"},
    {"id": "m6",  "stage": "R32", "t1": "西班牙",   "t2": "奥地利",   "next_id": "m19", "next_slot": "t2"},
    {"id": "m7",  "stage": "R32", "t1": "美国",     "t2": "波黑",     "next_id": "m20", "next_slot": "t1"},
    {"id": "m8",  "stage": "R32", "t1": "比利时",   "t2": "塞内加尔", "next_id": "m20", "next_slot": "t2"},

    # ========================
    # 右半区 32强 (R32) — 初始队伍已知
    # ========================
    {"id": "m9",  "stage": "R32", "t1": "巴西",     "t2": "日本",     "next_id": "m21", "next_slot": "t1"},
    {"id": "m10", "stage": "R32", "t1": "科特迪瓦", "t2": "挪威",     "next_id": "m21", "next_slot": "t2"},
    {"id": "m11", "stage": "R32", "t1": "墨西哥",   "t2": "厄瓜多尔", "next_id": "m22", "next_slot": "t1"},
    {"id": "m12", "stage": "R32", "t1": "英格兰",   "t2": "刚果金",   "next_id": "m22", "next_slot": "t2"},
    {"id": "m13", "stage": "R32", "t1": "阿根廷",   "t2": "佛得角",   "next_id": "m23", "next_slot": "t1"},
    {"id": "m14", "stage": "R32", "t1": "澳大利亚", "t2": "埃及",     "next_id": "m23", "next_slot": "t2"},
    {"id": "m15", "stage": "R32", "t1": "瑞士",     "t2": "阿尔及利亚","next_id": "m24", "next_slot": "t1"},
    {"id": "m16", "stage": "R32", "t1": "哥伦比亚", "t2": "加纳",     "next_id": "m24", "next_slot": "t2"},

    # ========================
    # 左半区 16强 (R16)
    # ========================
    {"id": "m17", "stage": "R16", "next_id": "m25", "next_slot": "t1"},
    {"id": "m18", "stage": "R16", "next_id": "m25", "next_slot": "t2"},
    {"id": "m19", "stage": "R16", "next_id": "m26", "next_slot": "t1"},
    {"id": "m20", "stage": "R16", "next_id": "m26", "next_slot": "t2"},

    # ========================
    # 右半区 16强 (R16)
    # ========================
    {"id": "m21", "stage": "R16", "next_id": "m27", "next_slot": "t1"},
    {"id": "m22", "stage": "R16", "next_id": "m27", "next_slot": "t2"},
    {"id": "m23", "stage": "R16", "next_id": "m28", "next_slot": "t1"},
    {"id": "m24", "stage": "R16", "next_id": "m28", "next_slot": "t2"},

    # ========================
    # 左半区 8强 (QF)
    # ========================
    {"id": "m25", "stage": "QF", "next_id": "m29", "next_slot": "t1"},
    {"id": "m26", "stage": "QF", "next_id": "m29", "next_slot": "t2"},

    # ========================
    # 右半区 8强 (QF)
    # ========================
    {"id": "m27", "stage": "QF", "next_id": "m30", "next_slot": "t1"},
    {"id": "m28", "stage": "QF", "next_id": "m30", "next_slot": "t2"},

    # ========================
    # 左半区 半决赛 (SF) — 败者去季军赛 t1
    # ========================
    {"id": "m29", "stage": "SF", "next_id": "m31", "next_slot": "t1",
     "loser_next_id": "m_bronze", "loser_slot": "t1"},

    # ========================
    # 右半区 半决赛 (SF) — 败者去季军赛 t2
    # ========================
    {"id": "m30", "stage": "SF", "next_id": "m31", "next_slot": "t2",
     "loser_next_id": "m_bronze", "loser_slot": "t2"},

    # ========================
    # 决赛 (FINAL)
    # ========================
    {"id": "m31", "stage": "FINAL", "next_id": "champion", "next_slot": "t1"},

    # ========================
    # 冠军展示 (CHAMPION) — 虚拟节点，只存 t1
    # ========================
    {"id": "champion", "stage": "CHAMPION"},

    # ========================
    # 季军赛 (BRONZE)
    # ========================
    {"id": "m_bronze", "stage": "BRONZE"},
]


def seed_database(db_session, force: bool = False):
    """
    如果 matches 表为空（或 force=True），插入全部种子数据。
    使用 merge() 避免重复插入时报错。
    """
    from sqlalchemy import inspect

    # 检查表是否已有数据
    count = db_session.query(Match).count()
    if count > 0 and not force:
        return  # 已有数据，跳过

    for item in SEED_MATCHES:
        match = Match(
            id=item["id"],
            stage=item["stage"],
            t1=item.get("t1"),
            t2=item.get("t2"),
            winner=item.get("winner"),
            next_id=item.get("next_id"),
            next_slot=item.get("next_slot"),
            loser_next_id=item.get("loser_next_id"),
            loser_slot=item.get("loser_slot"),
        )
        db_session.merge(match)

    db_session.commit()
