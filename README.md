# LLM Battlefield ⚔️

对比展示多个 AI 模型对同一问题的回答效果。**纯静态站点**，可直接部署到 GitHub Pages。

## 在线演示

部署后可通过 `https://你的用户名.github.io/llm-battlefield-0/` 访问

## 特性

- 🚀 **纯静态部署**: 无需后端服务器，直接部署到 GitHub Pages
- 🤖 **多模型对比**: 同时对比 8+ 个 AI 模型的回答
- 💻 **代码渲染**: 在沙箱 iframe 中实时渲染生成的 HTML/CSS/JS 代码
- ⏱️ **性能指标**: 显示每个模型的响应时间和 token 消耗
- ⚙️ **可配置**: 通过 YAML 文件轻松配置模型和题目

## 工作流程

```
1. 配置题目 (backend/questions.yaml)
         ↓
2. 运行生成脚本 (python generate.py)
         ↓
3. 结果保存到前端 (frontend/public/*.json)
         ↓
4. 构建并部署 (npm run build → GitHub Pages)
```

## 快速开始

### 1. 安装依赖

```bash
# 后端 (仅用于生成结果)
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 前端
cd ../frontend
npm install
```

### 2. 配置 API Key

```bash
cd backend
echo "OPENROUTER_API_KEY=你的API密钥" > .env
```

获取 API Key: https://openrouter.ai/keys

### 3. 生成结果

```bash
cd backend
./venv/bin/python generate.py
```

结果会自动保存到 `frontend/public/` 目录。

### 4. 本地预览

```bash
cd frontend
npm run dev
# 访问 http://localhost:5173
```

### 5. 构建生产版本

```bash
cd frontend
npm run build
# 生成的文件在 dist/ 目录
```

## 部署到 GitHub Pages

### 方法 1: 使用 GitHub Actions (推荐)

1. 将代码推送到 GitHub 仓库

2. 创建 `.github/workflows/deploy.yml`:

```yaml
name: Deploy to GitHub Pages

on:
  push:
    branches: [main]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
      
      - name: Install and Build
        run: |
          cd frontend
          npm ci
          npm run build
      
      - name: Deploy
        uses: peaceiris/actions-gh-pages@v3
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./frontend/dist
```

3. 在仓库设置中启用 GitHub Pages，选择 `gh-pages` 分支

### 方法 2: 手动部署

```bash
cd frontend
npm run build
# 将 dist/ 目录内容上传到 GitHub Pages 或任何静态托管服务
```

## 项目结构

```
llm-battlefield-0/
├── backend/
│   ├── generate.py       # 🔧 CLI 生成工具
│   ├── config.py         # 配置加载器
│   ├── openrouter.py     # OpenRouter API 客户端
│   ├── questions.yaml    # 模型和题目配置
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   ├── config.json   # 📄 生成的配置
│   │   └── results.json  # 📄 生成的结果
│   ├── src/
│   │   ├── App.tsx       # 主应用
│   │   └── components/   # UI 组件
│   ├── dist/             # 📦 构建输出 (部署这个)
│   └── package.json
└── README.md
```

## CLI 命令

```bash
# 生成所有结果
python generate.py

# 检查结果状态
python generate.py --check
```

## 自定义配置

编辑 `backend/questions.yaml`:

```yaml
models:
  - id: gpt-4o
    name: GPT-4o
    openrouter_id: openai/gpt-4o
  # 添加更多模型...

questions:
  - id: clock
    title: 模拟时钟
    type: code  # 'code' 渲染代码, 'text' 显示文本
    prompt: |
      生成一个模拟时钟...
  # 添加更多题目...
```

## 默认配置

### 模型 (8个)
- GPT-4o, GPT-4o Mini
- Claude 3.5 Sonnet, Claude 3.5 Haiku
- Gemini 2.0 Flash
- DeepSeek V3
- Qwen 2.5 72B
- Llama 3.3 70B

### 题目 (5个)
1. 🕐 模拟时钟 - 实时显示时间的模拟钟表
2. 🎾 弹跳小球 - 多个彩色小球在容器内弹跳
3. ✨ 粒子系统 - 跟随鼠标的粒子效果
4. 🐍 贪吃蛇游戏 - 经典贪吃蛇游戏
5. 📊 排序算法可视化 - 冒泡排序动画

## License

MIT
