# 🎨 Agnes AI 图像生成器

> 简洁优雅的 Web 界面，通过提示词驱动 **Agnes Image 2.0 Flash** 模型生成图像。

![UI Screenshot](https://img.shields.io/badge/Flask-3.x-000?logo=flask)
![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ 特性

- **🏎️ 高速生成** — 基于 Agnes Image 2.0 Flash 模型，秒级出图
- **🖼️ 画廊展示** — 生成的图像自动以卡片网格展示，支持点击放大
- **⬇️ 一键下载** — 每张图都附带下载和复制按钮
- **📐 多尺寸支持** — 方形 / 竖版 / 横版，适配不同场景
- **⌨️ 快捷键** — `Ctrl + Enter` 快速生成
- **📋 历史记录** — 本会话内的所有生成记录（重启清空）
- **🔒 本地配置** — API Key 存于 `.env` 文件，不暴露在浏览器

---

## 📦 项目结构

```
agnes-ai-image-app/
├── .env                  # 配置文件（API Key、模型、地址）
├── app.py                # Flask 后端
├── requirements.txt      # Python 依赖
├── templates/
│   └── index.html        # 前端页面（单页应用）
└── README.md
```

---

## 🚀 快速开始

### 1️⃣ 安装依赖

```bash
cd agnes-ai-image-app
uv pip install -r requirements.txt
```

> 如果没有 `uv`，也可以用 `pip`：
> ```bash
> pip install -r requirements.txt
> ```

### 2️⃣ 配置 API

编辑项目根目录下的 `.env` 文件：

```env
# Agnes AI 图像生成配置
BASE_URL=https://apihub.agnes-ai.com/v1
MODEL=agnes-image-2.0-flash
API_KEY=your_actual_api_key_here
```

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `BASE_URL` | API 基础地址 | `https://apihub.agnes-ai.com/v1` |
| `MODEL` | 模型名称 | `agnes-image-2.0-flash` |
| `API_KEY` | 你的 API 密钥 | （必填） |

### 3️⃣ 启动服务

```bash
uv run python app.py
# 或者
python app.py
```

终端输出类似：

```
  🎨 Agnes AI 图像生成器已启动
  🌐 打开浏览器访问: http://127.0.0.1:5000
  📝 模型: agnes-image-2.0-flash
  🔑 API 密钥: 已配置 ✓
```

### 4️⃣ 打开浏览器

访问 [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 🧠 使用方式

1. 在输入框中用**中文或英文**描述你想要的画面
2. 选择生成数量和图片尺寸
3. 点击 **✨ 生成图像** 或按 `Ctrl + Enter`
4. 等待几秒，图像就会出现在画廊中
5. 点击图片可全屏查看，点击 **⬇ 下载** 保存到本地

### 💡 提示词示例

| 类型 | 提示词 |
|------|--------|
| 🎨 数字艺术 | `一只穿着宇航服的猫在火星上弹吉他，数字艺术风格` |
| 🌅 风景 | `日落时分的赛博朋克城市天际线，霓虹灯光，雨夜，8K` |
| 🎭 插画 | `中国水墨风格的龙，黑白，留白意境` |
| 🏛️ 建筑 | `由玻璃和钢铁构成的未来主义图书馆，悬浮岛屿，概念设计` |

---

## ⚙️ 技术细节

- **后端**: Flask 3.x（Python），轻量代理 API 调用
- **前端**: 原生 HTML + CSS + JS，无任何前端框架依赖
- **API**: 兼容 OpenAI 图像生成接口规范
- **通信**: 前端 → Flask 后端代理 → Agnes AI API，避免 CORS 问题

### API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/` | 首页 |
| `GET` | `/api/config` | 获取当前配置（不暴露 API Key） |
| `POST` | `/api/generate` | 提交生成任务 |
| `GET` | `/api/image/<id>` | 代理下载图片 |
| `GET` | `/api/history` | 获取本次会话历史 |

### POST `/api/generate` 请求体

```json
{
  "prompt": "一幅赛博朋克风格的东京夜景",
  "n": 2,
  "size": "1024x1024"
}
```

### POST `/api/generate` 响应

```json
{
  "images": [
    { "type": "url", "data": "https://..." },
    { "type": "b64", "data": "base64_encoded_data" }
  ],
  "created": 1712345678
}
```

---

## 🔧 自定义

### 更换端口

```bash
# 设置端口环境变量
export PORT=8080
python app.py
```

### 使用不同模型

编辑 `.env` 中的 `MODEL` 字段即可切换模型（需 Agnes AI API 支持）。

---

## 📄 许可证

MIT License © 2025

---

## 🙏 鸣谢

- [Agnes AI](https://agnes-ai.com/) — 提供强大的图像生成 API
- [Flask](https://flask.palletsprojects.com/) — 轻量 Python Web 框架
