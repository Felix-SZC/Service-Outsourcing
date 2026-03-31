# 凌云智感 Web（演示版）

前端使用 `Vue 3 + Vite + Element Plus`，后端使用 `Flask`（可选）。

## 1) 环境要求

- Node.js 18+
- Python 3.10+（仅在 `real` 模式下需要）

## 2) 启动前端

在 `web` 目录执行：

```bash
npm install
npm run dev
```

访问：<http://localhost:5173>

## 3) 处理模式（现在由代码配置）

模式不再在网页切换，请到 `src/stores/demoMode.js` 修改：

- `DEMO_MODE = 'preset'`：前端预置数据演示（不依赖后端）
- `DEMO_MODE = 'real'`：上传到 Flask 接口处理（需要启动后端）
- `SHOW_MODE_HINT = true/false`：是否在首页显示“当前模式”提示

## 4) 启动后端（仅 `real` 模式需要）

在 `web/server` 目录执行：

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

后端地址：<http://127.0.0.1:5000>  
接口：
- `GET /api/health`
- `POST /api/detect`（上传字段名：`file`）

## 5) 常用命令

```bash
npm run build
npm run preview
```

## 6) 常见问题

- 提示后端不可用：确认已启动 `web/server/app.py`，且模式为 `real`
- `ModuleNotFoundError`：在当前 Python 环境执行 `python -m pip install -r requirements.txt`
- 图表不显示：先执行 `npm install`，再刷新页面
