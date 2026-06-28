# worldcup

## 项目简介

这是一个世界杯淘汰赛预测应用，后端使用 FastAPI + SQLite 实现，前端页面由 [index.html](index.html) 提供。项目启动后会自动创建数据库表并初始化比赛种子数据，支持查看比赛列表、树状赛程、更新胜者以及重置预测结果。

## 功能

- 查看全部比赛数据
- 查看树状赛程布局
- 更新某场比赛的胜者，并自动级联到下一轮
- 重置所有预测结果
- 重新初始化种子数据

## 启动方法

1. 创建并进入虚拟环境

	```powershell
	python -m venv .venv
	.\.venv\Scripts\Activate.ps1
	```

2. 安装依赖

	```powershell
	pip install -r requirements.txt
	```

3. 启动服务

	```powershell
	uvicorn main:app --reload --host 0.0.0.0 --port 8000
	```

4. 打开浏览器访问

	```
	http://127.0.0.1:8000
	```

## 说明

- 数据库文件默认使用 SQLite，本地会生成 worldcup.db
- 启动后可通过接口 [main.py](main.py) 中定义的路由进行数据操作
