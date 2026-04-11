# 凌云智感 Web 端 · 功能说明（全量）

本文档面向 **产品/答辩/交接**，按模块说明 `Service-Outsourcing/web` 前端已实现的能力、与后端的协作方式、数据落盘与权限边界。系统定位为 **实时航拍智能分析演示系统**（Vue 3 + Vite + Element Plus + Pinia）。

---

## 1. 系统概览

| 维度 | 说明 |
|------|------|
| 产品名 | 凌云智感 |
| 前端技术 | Vue 3（`<script setup>`）、Vue Router、Pinia、Element Plus、Axios、ECharts（部分图表页）、Mock.js（预置模式） |
| 后端（可选） | `web/server/app.py`（Flask），与前端通过 `/api/*` 通信；开发环境下 Vite 将 `/api` 代理到 `http://127.0.0.1:5000` |
| 运行模式 | 由 **`src/stores/demoMode.js`** 固定配置：`real`（真实调用 Flask）或 `preset`（纯前端模拟），**页面上不提供切换开关** |
| 认证模型 | **前端演示级**：用户与 token 存 `localStorage`，无真实服务端鉴权；管理员账号硬编码 |

---

## 2. 目标检测业务域

系统围绕 **7 类** 目标展示与统计（与后端 `CATEGORIES` 一致）：

`person`、`bicycle`、`car`、`freight_vehicle`、`tricycle`、`bus`、`motor`

多处页面提供 **「按类别筛选显示」**（多选下拉，不选表示显示全部）：离线对比、历史详情、管理员任务详情、实时监控控制面板等。

---

## 3. 路由与访问控制

### 3.1 公开页面（无需登录）

| 路径 | 名称 | 功能摘要 |
|------|------|----------|
| `/` | 重定向 | 跳转到 `/welcome` |
| `/welcome` | 欢迎页 | 品牌首屏、下滑展示系统介绍、使用流程、FAQ、用户反馈表单；「立即登录」进入登录 |
| `/privacy` | 隐私协议 | 独立隐私说明页（登录流程中可新窗口打开） |
| `/login` | 用户登录 | 用户名密码、**必须勾选同意隐私协议**；可跳转管理员登录页 |
| `/register` | 用户注册 | 本地注册用户（写入 Pinia + localStorage） |
| `/admin/login` | 管理员登录 | 独立管理员入口 |

**已登录用户** 若再访问登录/注册/管理员登录页，路由会重定向到工作台（普通用户 → `/dashboard`，管理员 → `/admin/users`）。访问 `/welcome` 且已登录时同样会跳走。

### 3.2 需登录的普通用户页面

| 路径 | 标题（浏览器） | 功能摘要 |
|------|----------------|----------|
| `/dashboard` | 首页 | 展示「处理方式」入口卡片；可选显示当前 `real`/`preset` 模式说明 |
| `/about-us` | 关于我们 | 团队介绍（5D）、分工与项目背景、标签展示 |
| `/about-model` | 关于模型 | YOLOv26 结构图、技术要点、演示用指标卡片 |
| `/usage` | 使用方法 | 文字版使用步骤与测试指标说明 |
| `/history` | 历史记录 | **当前登录用户** 的任务列表；查看详情弹窗（原图/视频 + 检测叠加 + 类别筛选 + 图片类统计表） |
| `/offline` | 离线智能分析 | 多文件上传、队列、对比视图、检测、导出、写历史 |
| `/realtime` | 实时监控预警 | 双流画面、状态板、控制条、类别筛选、阈值/抽帧、可选本地上传视频源、录制按钮（前端状态） |

**历史说明**：`/batch` 会 **重定向到 `/offline`**；源码中存在 `BatchAnalysis.vue`，但 **未挂载在路由上**，日常入口为离线页的多文件能力。

### 3.3 管理员专属

| 路径 | 说明 |
|------|------|
| `/admin` | 布局壳，默认重定向到 `/admin/users` |
| `/admin/users` | 用户管理：分页查看注册用户、「重置密码」为模拟确认流程；「禁用账户」按钮禁用 |
| `/admin/tasks` | 数据处理监控：全量任务列表分页、检测标签汇总、「查看详情」弹窗（与历史详情类似的叠加预览） |
| `/admin/feedback` | 反馈管理：排序、按状态筛选、多选批量删除、单条处理/改状态/删除/备注 |
| `/admin/login-stats` | 用户登录统计（**写死演示表格数据**），需 `requiresAdmin`；顶部导航仅管理员可见入口 |

非管理员访问 `requiresAdmin` 路由时，提示无权限并回到 `/dashboard`。

### 3.4 兜底

未知路径统一重定向到 `/`（再进欢迎页）。

---

## 4. 全局 UI 与交互

- **页面切换动画**：`App.vue` 中为 `router-view` 提供淡入淡出 + 轻微位移。
- **顶栏 `AppHeader`**（登录后多数页面）：品牌（点击回首页）、主导航（主页面 / 关于我们 / 关于模型 / 使用方法 / 历史记录）、管理员额外「登录统计」、当前用户名、退出（清 token 并回欢迎页）。
- **欢迎页背景**：优先加载 `public/landing-bg.jpg`；无文件时深蓝渐变遮罩。

---

## 5. 核心页面功能详解

### 5.1 欢迎页 `/welcome`

- **首屏**：标语、产品名、副标题、进入登录 CTA、向下滚动引导。
- **系统介绍**（`SystemIntroduction`）、**使用流程**（`UsageFlow`）、**FAQ**（`FaqSection`）。
- **用户反馈**（`FeedbackSection`）：联系方式（选填）、多行正文、提交后写入 `feedback` Store 并持久化；**匿名提交**（不附带登录用户名）。

### 5.2 登录 `/login` 与注册 `/register`

- **登录**：校验隐私勾选；调用 `userStore.login`（普通用户从本地用户表匹配用户名密码）。
- **注册**：用户名唯一性检查；密码 **明文** 存入本地列表（注释已说明生产应加密）。
- **管理员登录**：`/admin/login`，`login({ ..., role: 'admin' })`，账号密码 **`admin` / `admin`**（硬编码）。

### 5.3 首页 `/dashboard`

- 文案引导选择离线或实时监控。
- **`ModeCards`**：两张大卡片分别进入 `/offline`、`/realtime`；若 `showModeHint` 为 true，展示当前为「真实模型处理」或「预输出演示模式」的说明。

### 5.4 离线智能分析 `/offline`

**文件与队列**

- 支持 **拖拽/点击**，**多选**，格式：`JPG`、`PNG`、`MP4`、`MOV`（MIME 与扩展名双重校验）。
- **任务队列表格**：文件名、类型（图/视频）、状态（待处理/处理中/完成/失败）、检测数、**导出**按钮。
- 点击行切换「当前激活项」，驱动对比区与检测数据。

**对比视图**

- 左侧：原始媒体（图或带控件视频）。
- 右侧：`DetectionOverlay` 在原始画上叠加框（支持视频逐帧 `frames` 数据）。
- **类别筛选**：工具栏多选；仅影响叠加显示，不重新请求推理。
- **放大预览**弹窗：原始为纯媒体；结果为 Overlay。
- **半屏全屏**：调用浏览器 Fullscreen API。

**处理逻辑**

- **`real` 模式**：对每个队列项 `POST /api/detect`，字段名 `file`；解析返回的 `detections`、`categoryCount`、`artifacts`、`frames`、`inference_ms`、`saved_path`、`saved_name` 等。
- **`preset` 模式**：本地 `generateDetections` 模拟结果；可无文件时点「开始处理」走纯演示进度条；或带文件逐条模拟延迟。
- **预置模式专属**：「加载示例结果」按钮，拉取 `getPresetOfflineResult()` 填充统计与框（用于无后端时看叠加）。

**历史写入**

- 每项完成后 `taskStore.addTask`，类型为「离线分析」，包含文件名、类型、`detection` 统计、`detections` 坐标、`originalImage`（真实模式为 `/api/uploads/...` URL）、`frames` 等。

**导出（行内「导出」）**

- 视频且后端提供 `artifacts.frame_json`：下载该 JSON。
- 否则下载汇总检测 JSON（含 `categoryCount`、框、时间、耗时、模式等）。
- 若 `artifacts` 含标注视频/逐帧 zip/标注图，会 **依次尝试下载**（`fetch` + 触发浏览器下载）。

**其他**

- `beforeunload` 时 `sendBeacon` 调 `/api/realtime/stop?cleanup=1`，避免关页遗留实时任务（与离线页生命周期绑定）。

### 5.5 实时监控预警 `/realtime`

**布局**

- 顶部三卡片摘要：输入源、处理策略（抽帧间隔 + 阈值）、运行状态 + FPS。
- **双流**：`StreamPanel` ×2（原始 / 结果），支持大图模式 props。
- 下方两栏：**系统状态**（`StatusBoard`）、**控制面板**（类别多选 + `ControlBar`）。

**控制条 `ControlBar`**

- 开始/停止检测、视频源字符串（文件名、本机绝对路径、`rtsp://` 等）、**选择视频**（本地文件）、置信度滑块、抽帧间隔数字、开始/停止录制（**目前主要为前端状态与消息**，不单独调用后端录制 API）。

**后端可用时**

- `POST /api/realtime/start`：支持 **JSON body**（源、阈值、抽帧、`draw_classes`）或 **multipart**（上传文件 + 表单字段）。
- 启动后原始/结果 URL 带时间戳防缓存：`/api/realtime/raw_stream.jpg`、`/api/realtime/frame_stream.jpg`。
- 定时 `GET /api/realtime/status` 同步 `running`、CPU/内存/温度/FPS 等展示字段。
- **`watch`** 阈值、抽帧、筛选类别 → 防抖后 `POST /api/realtime/config` 推送后端。

**后端不可用或请求失败**

- 进入 **模拟模式**：本地随机状态 tick、提示「后端暂不可用，使用本地预览」；视频源可回退到 `public/demo.mp4` 循环（见 `initBackendStatus`）。

**停止**

- `POST /api/realtime/stop`；停止后写入一条任务历史「实时监控」。
- 关页同上 sendBeacon 清理。

### 5.6 历史记录 `/history`

- 表格字段：任务 ID、提交时间、类型（离线/实时标签色）、文件名、检测类别标签云、操作「查看详情」。
- **数据范围**：仅 **`task.user === 当前登录用户名`** 的记录。
- **详情弹窗**：双栏媒体 + `DetectionOverlay` + 类别筛选；图片任务额外展示「类别统计表」（可随筛选过滤统计行）。

### 5.7 使用方法 `/usage`

- 分步骤说明：演示模式配置、离线、实时、历史、管理员登录统计等。
- 附「系统测试指标」占位说明（精度/速度/鲁棒性），便于答辩替换真实数据。

### 5.8 关于我们 / 关于模型

- 静态内容与一张 `public/model.png` 结构示意图（关于模型页）。

### 5.9 管理员 · 用户管理 `/admin/users`

- 数据源：`userStore.users`（注册产生），按注册时间倒序。
- 分页；重置密码为 **模拟流程**（MessageBox + 成功提示），不修改真实存储密码。

### 5.10 管理员 · 数据处理 `/admin/tasks`

- 数据源：`taskStore.tasks`（全用户离线+实时产生的记录）。
- 分页、检测摘要、详情弹窗逻辑接近用户历史页。

### 5.11 管理员 · 反馈管理 `/admin/feedback`

- 数据源：`feedbackStore.feedbacks`（欢迎页提交）。
- 排序：最新/最早；状态筛选：待处理、处理中、已解决、技术暂缓、无效反馈、重复反馈等。
- 表格多选 + 批量删除；单条「处理/详情」弹窗可改状态、填管理员备注、删除。

### 5.12 管理员 · 登录统计 `/admin/login-stats`

- **纯前端写死** 的两组数据（近一小时 / 近一天切换），用于演示大屏或答辩；**不与真实登录日志同步**。

---

## 6. 状态管理与本地持久化

| Store | 文件 | 持久化键（localStorage） | 作用 |
|-------|------|-------------------------|------|
| `user` | `stores/user.js` | `lingyun_token`、`lingyun_user_info`、`lingyun_all_users` | token、当前用户信息、注册用户表 |
| `tasks` | `stores/tasks.js` | `lingyun_all_tasks` | 全局任务列表（历史与管理台共用） |
| `feedback` | `stores/feedback.js` | `lingyun_feedback_data` | 用户反馈列表 |
| `demoMode` | `stores/demoMode.js` | 无（代码常量） | `DEMO_MODE`、`SHOW_MODE_HINT` |

**Axios 实例**（`utils/request.js`）：`baseURL: '/api'`，请求头可带 `Bearer` token（演示用）；响应 `401` 会登出并跳转登录（若后端返回 401）。

---

## 7. 后端 API 一览（与前端约定）

以下路径均相对于 **`/api`**（Vite 开发代理后等价于 Flask 上同名路由）。

| 方法 | 路径 | 用途 |
|------|------|------|
| GET | `/health` | 健康检查 |
| POST | `/detect` | 离线检测上传，`file` 字段 |
| GET | `/artifacts/<path>` | 检测产物（标注视频、zip、json 等） |
| GET | `/uploads/<name>` | 上传文件静态访问（离线历史 `originalImage`） |
| POST | `/realtime/start` | 启动实时检测（JSON 或 multipart） |
| POST | `/realtime/stop` | 停止；支持 query `cleanup` 供 sendBeacon |
| GET | `/realtime/status` | 运行状态与资源信息 |
| POST | `/realtime/config` | 推送阈值、抽帧、`draw_classes` |
| GET | `/realtime/frame.jpg`、`raw_frame.jpg` | 单帧结果/原图 |
| GET | `/realtime/frame_stream.jpg`、`raw_stream.jpg` | 流式 JPEG（前端用 img 轮询） |
| GET | `/realtime/result.mp4` | 实时结果录像（若后端生成） |

具体字段以后端 `app.py` 实现为准。

---

## 8. 构建、预览与「看起来像回档」的说明

- **开发**：`npm run dev` → 默认 `5173`，走源码 + 代理，适合改 UI 即时生效。
- **生产预览**：`npm run build` 生成 `dist/`，`npm run preview` **只服务构建产物**；若改源码未重新 build，浏览器会看到 **旧界面**。
- **强缓存**：大版本更新后建议硬刷新或无痕窗口。
- **局域网访问预览**：`npm run preview -- --host 0.0.0.0 --port 4173`（示例）。

---

## 9. 已知边界与演示性质说明（答辩可主动说明）

1. **无真实服务端用户体系**：密码明文、token 伪造简单，仅用于演示。
2. **管理员账号固定**：`admin` / `admin`。
3. **登录统计页**：数据为静态示例，非审计日志。
4. **实时监控「录制」**：以界面状态为主，是否产生服务器侧录像取决于后端实现。
5. **Flask 开发服务器**：`app.py` 默认监听 `127.0.0.1` 时，仅本机可访问；局域网联调需改为 `0.0.0.0` 并放行防火墙。
6. **源码中的 `BatchAnalysis.vue`**：依赖不存在的 `useHistoryStore`，且路由已合并到离线页；**不要单独挂载该组件**，否则可能构建失败。

---

## 10. 文档与代码对照索引

| 需求 | 主要代码位置 |
|------|----------------|
| 路由与守卫 | `src/router/index.js` |
| 演示模式 | `src/stores/demoMode.js` |
| 离线检测与导出 | `src/views/OfflineAnalysis.vue` |
| 实时监控 | `src/views/RealtimeMonitor.vue`、`src/components/realtime/*` |
| 历史记录 | `src/views/HistoryPage.vue` |
| 管理台 | `src/views/admin/*.vue`、`src/layouts/AdminLayout.vue` |
| 欢迎页与反馈 | `src/views/Landing.vue`、`src/components/landing/*` |
| 代理 | `vite.config.js` → `server.proxy['/api']` |

---

*文档版本：与仓库前端源码同步整理；若增删页面或接口，请同步更新本节。*
