
# 角色设定
你是一名资深后端开发工程师，擅长 Python FastAPI 和 SQLAlchemy。

# 项目背景
我有一个世界杯淘汰赛预测的**前端树状图工具**（纯HTML/JS），目前所有数据都存储在前端内存中。现在需要你为它编写一个**完整的后端服务**，实现数据持久化、级联更新逻辑和 RESTful API。

# 前端核心数据结构（请严格参考）
前端使用一个 `matches` 对象来管理所有比赛，每场比赛的结构如下：
```javascript
{
  stage: 'R32' | 'R16' | 'QF' | 'SF' | 'FINAL' | 'BRONZE',
  t1: string | null,        // 队伍1名称
  t2: string | null,        // 队伍2名称
  winner: string | null,    // 胜者（等于 t1 或 t2 的值）
  next: string | null,      // 下一场比赛的 ID
  nextSlot: 't1' | 't2' | null, // 胜者晋级到下一场比赛的哪个位置
  loserNext: string | null, // （仅半决赛使用）败者去往的比赛ID（季军赛）
  loserSlot: 't1' | 't2' | null // 败者去到季军赛的哪个位置
}
```

**已知的固定比赛 ID 列表**（共 32 场初始对阵 + 15 场后续比赛 + 冠军 + 季军赛）：
- 左半区 32强：m1 ~ m8
- 左半区 16强：m17 ~ m20
- 左半区 8强：m25 ~ m26
- 左半区 半决赛：m29
- 右半区 32强：m9 ~ m16
- 右半区 16强：m21 ~ m24
- 右半区 8强：m27 ~ m28
- 右半区 半决赛：m30
- 决赛：m31
- 冠军展示：champion（虚拟节点，只存胜者）
- 季军赛：m_bronze

# 后端技术栈要求
- 语言：Python 3.10+
- 框架：FastAPI
- 数据库：SQLite（使用 SQLAlchemy ORM）
- 数据校验：Pydantic v2
- 跨域：启用 CORS 中间件

# 数据模型设计（数据库表）
请设计一张 `matches` 表，字段必须完全对应前端数据结构：
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | String (PK) | 比赛唯一标识，如 'm1', 'm17', 'm31', 'm_bronze' |
| stage | String | 轮次：R32, R16, QF, SF, FINAL, BRONZE, CHAMPION |
| t1 | String (nullable) | 队伍1名称 |
| t2 | String (nullable) | 队伍2名称 |
| winner | String (nullable) | 胜者名称（等于 t1 或 t2） |
| next_id | String (nullable) | 下一场比赛的 ID（外键关联） |
| next_slot | String (nullable) | 't1' 或 't2' |
| loser_next_id | String (nullable) | 败者下一场比赛 ID（仅半决赛用） |
| loser_slot | String (nullable) | 't1' 或 't2' |

# 核心业务逻辑（最关键！）
当客户端调用 `PUT /api/matches/{match_id}` 更新某场比赛的胜者时，后端必须**自动执行级联更新**，逻辑如下：

1. 更新当前比赛的 `winner` 字段为指定的队伍名称。
2. **胜者晋级**：
   - 如果当前比赛的 `next_id` 不为空，将胜者名称填入下一场比赛对应的 `next_slot`（t1 或 t2）中。
   - 然后**递归清理**下游所有关联数据：
     - 清空下一场比赛的 `winner`。
     - 如果下一场比赛还有 `next_id`，继续递归清空（一直清到冠军和季军赛为止）。
3. **败者掉落（仅半决赛适用）**：
   - 如果当前比赛的 `loser_next_id` 不为空（即 m29 或 m30），计算败者（即未被选中的另一方）。
   - 将败者名称填入 `loser_next_id` 对应的 `loser_slot`（t1 或 t2）中。
   - **同时清空季军赛（m_bronze）的 `winner` 字段**，因为参赛者发生了变动。
4. **特殊节点处理**：
   - 当决赛（m31）产生胜者时，将胜者名称同步写入 `id='champion'` 的记录的 `t1` 字段（冠军展示）。
   - 季军赛（m_bronze）可以独立选择胜者，不触发任何晋级。

# API 接口设计
请提供以下 5 个端点：

| 方法 | 路径 | 功能 | 备注 |
|------|------|------|------|
| GET | /api/matches | 获取所有比赛数据 | 返回完整的比赛列表（含所有字段） |
| GET | /api/matches/tree | 获取树状结构数据 | 按 9 列布局分组返回（供前端渲染） |
| PUT | /api/matches/{match_id} | 更新某场比赛的胜者 | 请求体：`{ "winner": "队伍名" }`，触发级联更新 |
| POST | /api/reset | 重置所有预测 | 将所有比赛的 winner、t1/t2（非初始32强）清空，恢复初始状态 |
| GET | /api/init | 初始化/重建数据 | 如果数据库为空，插入全部 32 场初始对阵及所有空节点 |

# 初始化数据（种子数据）
当数据库首次启动时，请自动植入以下初始 32 强对阵（其余比赛的 t1/t2 初始为 null）：
- 左半区：GER vs PAR, FRA vs SWE, RSA vs CAN, NED vs MAR, POR vs CRO, ESP vs AUT, USA vs BIH, BEL vs SEN
- 右半区：BRA vs JPN, CIV vs NOR, MEX vs ECU, ENG vs COD, ARG vs CPV, AUS vs EGY, SUI vs ALG, COL vs GHA
- 所有 `next_id` / `next_slot` / `loser_next_id` / `loser_slot` 的关系请严格参考前端 JavaScript 中的 `matches` 对象定义。

# 交付物清单
请生成以下完整文件，并附上启动命令：
1. `main.py` - FastAPI 入口，包含路由和 CORS 配置
2. `database.py` - SQLAlchemy 数据库连接和会话管理
3. `models.py` - 数据库 ORM 模型定义
4. `schemas.py` - Pydantic 请求/响应模型
5. `crud.py` - 核心业务逻辑（级联更新、初始化、重置）
6. `seed.py` - 种子数据初始化脚本（可在启动时自动调用）
7. `requirements.txt` - 项目依赖列表

# 额外要求
- 所有 API 响应必须包含统一的 `code`、`message`、`data` 字段格式。
- 启动服务后，前端（运行在任意端口）通过 `http://localhost:8000` 访问时不能有跨域错误。
- 请提供清晰的代码注释和简单的启动说明（`uvicorn main:app --reload`）。
