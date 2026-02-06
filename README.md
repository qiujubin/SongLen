# Songlen - 简谱练习伴侣

<div align="center">

**专为音乐人设计的 Web 端简谱与音频练习工具**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Vue 3](https://img.shields.io/badge/Vue-3.x-4FC08D?style=flat&logo=vue.js)](https://vuejs.org/)
[![Element Plus](https://img.shields.io/badge/Element_Plus-2.x-409EFF?style=flat)](https://element-plus.org/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python)](https://www.python.org/)

</div>

---

## 📖 项目简介

Songlen 是一个功能强大的音乐练习工具，帮助音乐人管理简谱、同步音频，并通过智能播放控制提升练习效率。无论你是在学习新曲目、扒谱，还是进行日常练习，Songlen 都能为你提供专业的支持。

### ✨ 核心特性

- 🎼 **智能简谱渲染** - 支持图片和文本简谱，自动识别调号、八度标记
- 🎵 **多音轨管理** - 原曲、伴奏、示范音轨自由切换
- 🔗 **精准同步绑定** - 将音频时间戳绑定到每一行简谱
- ⚡ **高级播放控制** - 倍速播放、A-B 循环、自动跳过间奏
- 🎹 **内置节拍器** - 可调节 BPM，辅助节奏练习
- 📚 **歌单管理** - 创建自定义歌单，批量操作简谱
- 🎨 **网易云封面** - 一键搜索并下载歌曲封面

---

## 🚀 快速开始

### 一键启动（推荐）

**Windows 用户**：
```bash
# 启动服务（自动创建环境、安装依赖、启动前后端）
start_songlen.bat

# 停止所有服务
stop_songlen.bat
```

启动后会自动打开浏览器访问 `http://localhost:4123`

### 手动启动

#### 前置要求
- Python 3.11+
- Node.js 16+
- Conda（推荐）或 venv

#### 后端启动
```bash
cd backend

# 创建并激活 conda 环境
conda create -n songlen python=3.11
conda activate songlen

# 安装依赖
pip install -r requirements.txt

# 启动 FastAPI 服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端 API 文档：`http://localhost:8000/docs`

#### 前端启动
```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端应用：`http://localhost:4123`

---

## 📁 项目结构

```
songlen/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── main.py         # API 路由和应用配置
│   │   ├── models.py       # SQLAlchemy 数据模型
│   │   ├── schemas.py      # Pydantic 数据验证
│   │   ├── database.py     # 数据库连接
│   │   └── cover_service.py # 封面搜索下载服务
│   ├── static/             # 静态文件存储
│   │   ├── covers/         # 封面图片
│   │   ├── audios/         # 音频文件
│   │   └── sheets/         # 简谱文件
│   ├── tests/              # 测试文件
│   └── requirements.txt    # Python 依赖
│
├── frontend/               # Vue 3 前端
│   ├── src/
│   │   ├── views/
│   │   │   ├── Home.vue    # 歌单和简谱列表
│   │   │   ├── Detail.vue  # 核心练习界面
│   │   │   └── Edit.vue    # 简谱编辑表单
│   │   ├── components/     # 可复用组件
│   │   ├── stores/         # Pinia 状态管理
│   │   ├── router/         # Vue Router 配置
│   │   └── api.js          # Axios HTTP 客户端
│   └── package.json        # Node.js 依赖
│
├── .kiro/                  # Kiro IDE 配置
│   └── steering/           # 项目规范文档
├── PROJECT_DOCS.md         # 详细项目文档
├── start_songlen.bat       # Windows 一键启动脚本
└── stop_songlen.bat        # Windows 停止脚本
```

---

## 🎯 功能详解

### 1. 简谱管理

#### 歌单功能
- 创建、编辑、删除自定义歌单
- 设置默认歌单（删除非默认歌单时自动迁移简谱）
- 批量移动/删除简谱

#### 简谱格式
**图片简谱**：支持 JPG、PNG 格式

**文本简谱**：类 Markdown 格式，示例：
```
1=C 4/4
1 2 3 4 | 5 6 7 [1] |
(5) 6 7 1 | 2 3 4 5 |
1# 2 3 4 | 5b 6 7 1 |
```

#### 元数据
- 歌曲标题、歌手、作曲、作词、扒谱者
- 封面图片（支持上传或从网易云搜索）
- 详细备注信息

### 2. 智能简谱渲染

#### 自动格式化
- 数字 `1-7` 自动渲染为简谱符号
- 八度标记：`(1)` 低八度（下加点），`[1]` 高八度（上加点）
- 调号检测：`1=#` 升调模式，`1=C` 原调模式

#### 颜色编码
- **原调模式**：普通音符黑色，升号 `#` 蓝色
- **升调模式**：普通音符蓝色，降号 `b` 黑色
- 自动隐藏升降号字符，仅保留颜色提示

#### 视觉跟随
- 当前播放行高亮、加粗、放大
- 自动滚动保持当前行在视图中央

### 3. 音频同步与播放

#### 同步绑定
- 为每行简谱设置开始/结束时间戳
- 支持三个音轨独立绑定：原曲、伴奏、示范
- 同步数据导入：复制一个音轨的时间戳到另一个音轨

#### 播放控制
- **倍速播放**：0.5x - 1.5x（0.1x 步进）
- **音量控制**：0-100% 可调
- **A-B 循环**：设置循环起止点，重复练习
- **分段播放**：点击任意简谱行播放该段落

#### 键盘快捷键
| 快捷键 | 功能 |
|--------|------|
| `Space` | 播放/暂停 |
| `←` / `→` | 快退 5s / 快进 5s |
| `↑` / `↓` | 音量 +10% / -10% |
| `M` | 切换节拍器 |

### 4. 间奏智能管理

#### 自动检测
- 识别大于 10 秒的空白段落为间奏
- 区分前奏、间奏、尾奏

#### 自动跳过
- 开启后自动跳转至下一段开始前 3 秒
- 间奏期间显示"立即跳过"按钮

#### 倒计时提示
- 前奏（>3秒）显示 3-2-1 倒计时
- 间奏（>10秒）显示动感倒计时

### 5. 内置节拍器

- 基于 Web Audio API 的合成器实现
- BPM 范围：30-240
- 可独立开关，不影响音频播放

### 6. 网易云封面搜索

- 输入歌曲名称搜索网易云音乐
- 显示歌曲、歌手、专辑信息
- 一键下载封面到本地

---

## 🛠️ 技术栈

### 后端
- **框架**：FastAPI
- **数据库**：SQLite + SQLAlchemy ORM
- **文件处理**：Multipart 上传，UUID 文件命名
- **依赖**：
  - `uvicorn` - ASGI 服务器
  - `python-multipart` - 文件上传
  - `pydantic` - 数据验证
  - `requests` - HTTP 客户端

### 前端
- **框架**：Vue 3 (Composition API + Script Setup)
- **UI 库**：Element Plus（自动导入）
- **构建工具**：Vite
- **状态管理**：Pinia
- **HTTP 客户端**：Axios
- **样式**：Scoped CSS + SASS

---

## 📊 数据模型

### Playlist（歌单）
```python
id: int                 # 主键
name: str              # 歌单名称
is_default: bool       # 是否为默认歌单
created_at: datetime   # 创建时间
```

### Score（简谱）
```python
id: int                      # 主键
title: str                   # 歌曲标题
playlist_id: int             # 所属歌单
singer: str                  # 歌手
composer: str                # 作曲
lyricist: str                # 作词
transcriber: str             # 扒谱者
notes: str                   # 备注
sheet_type: str              # 简谱类型（file/text）
sheet_text: str              # 文本简谱内容
cover_path: str              # 封面路径
sheet_path: str              # 简谱文件路径
audio_backing_path: str      # 伴奏音频路径
audio_instrument_path: str   # 示范音频路径
audio_original_path: str     # 原曲音频路径
sync_original: JSON          # 原曲同步数据
sync_backing: JSON           # 伴奏同步数据
sync_instrument: JSON        # 示范同步数据
view_count: int              # 查看次数
created_at: datetime         # 创建时间
updated_at: datetime         # 更新时间
```

---

## 🧪 测试

### 后端测试
```bash
cd backend
pytest tests/
```

### 前端测试
```bash
cd frontend
npm run test
```

---

## 📝 API 文档

启动后端服务后，访问自动生成的 API 文档：

- **Swagger UI**：`http://localhost:8000/docs`
- **ReDoc**：`http://localhost:8000/redoc`

### 主要端点

#### 歌单管理
- `GET /playlists` - 获取所有歌单
- `POST /playlists` - 创建歌单
- `PUT /playlists/{id}` - 更新歌单
- `DELETE /playlists/{id}` - 删除歌单

#### 简谱管理
- `GET /scores/playlist/{playlist_id}` - 获取歌单内的简谱
- `POST /scores` - 创建简谱
- `GET /scores/{id}` - 获取简谱详情
- `PUT /scores/{id}` - 更新简谱
- `DELETE /scores/{id}` - 删除简谱
- `PUT /scores/{id}/sync` - 更新同步数据
- `POST /scores/{id}/view` - 增加查看次数

#### 批量操作
- `POST /scores/batch/delete` - 批量删除简谱
- `POST /scores/batch/move` - 批量移动简谱

#### 封面服务
- `GET /search/netease-cover?song_name={name}` - 搜索网易云封面
- `POST /download-cover` - 下载封面到本地

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发流程
1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'Add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 Pull Request

### 代码规范
- 后端：遵循 PEP 8 规范
- 前端：使用 ESLint + Prettier
- 提交信息：使用语义化提交规范

---

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的 Python Web 框架
- [Vue.js](https://vuejs.org/) - 渐进式 JavaScript 框架
- [Element Plus](https://element-plus.org/) - Vue 3 组件库
- [网易云音乐](https://music.163.com/) - 封面图片来源

---

## 📮 联系方式

如有问题或建议，欢迎通过以下方式联系：

- 提交 [Issue](../../issues)
- 发送邮件至：[your-email@example.com]

---

<div align="center">

**用心练习，用 Songlen 陪伴你的音乐之旅 🎵**

</div>
