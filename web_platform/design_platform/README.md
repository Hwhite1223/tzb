# EduBrain 设计平台

智能教育认知诊断平台，集成了先进的AI技术和深度学习模型。

## 📋 项目概述

本平台是一个完整的教育AI解决方案，提供以下核心功能：

### 🎯 核心功能
- 🧠 **智能认知诊断** - 深度知识图谱驱动的学生能力评估
- 📚 **个性化学习路径** - AI驱动的学习推荐系统
- 📊 **多维数据可视化** - 实时学习分析和进度追踪
- 🔄 **模型训练工作流** - 端到端的AI模型训练管道
- 🤖 **AI描述生成** - DeepSeek和Qwen3驱动的智能内容生成
- 📈 **向量化表示** - 高维语义向量空间分析

### 🚀 技术特色
- **深度知识图谱 (DKG)** - 构建学生-题目-知识点关系网络
- **多模型融合** - 集成ORCDF、NeuralCDM等先进认知诊断模型
- **实时AI推理** - 支持DeepSeek、Qwen3等大语言模型
- **向量化检索** - 768维语义向量空间搜索
- **响应式设计** - 现代化Web界面，支持移动端

## 🏗️ 项目结构

```
design_platform/
├── backend/                 # FastAPI 后端服务
│   ├── app/                # 应用核心代码
│   │   ├── api/           # API 路由
│   │   │   ├── datasets.py    # 数据集管理API
│   │   │   ├── training.py    # 模型训练API
│   │   │   ├── diagnosis.py   # 认知诊断API
│   │   │   └── embeddings.py  # 向量化API
│   │   ├── core/          # 核心配置
│   │   ├── models/        # 数据模型
│   │   │   ├── orcdf.py       # ORCDF模型实现
│   │   │   ├── neural_cdm.py  # NeuralCDM模型
│   │   │   └── dkg.py         # 深度知识图谱
│   │   ├── schemas/       # Pydantic 模式
│   │   ├── services/      # 业务逻辑
│   │   │   ├── ai_service.py  # AI推理服务
│   │   │   ├── embedding_service.py # 向量化服务
│   │   │   └── training_service.py  # 训练服务
│   │   └── main.py        # 应用入口
│   ├── data/              # 数据文件
│   │   ├── assistments/   # ASSISTments数据集
│   │   ├── junyi/         # Junyi Academy数据集
│   │   └── ednet/         # EdNet数据集
│   ├── datasets/          # 处理后的数据集
│   ├── models/            # 训练好的模型文件
│   ├── routes/            # 额外路由
│   ├── scripts/           # 工具脚本
│   ├── services/          # 服务层
│   ├── static/            # 静态文件
│   ├── tasks/             # 异步任务
│   ├── tests/             # 测试文件
│   ├── uploads/           # 上传文件
│   ├── requirements.txt   # Python 依赖
│   └── *.db              # SQLite 数据库
├── frontend/               # React 前端应用
│   ├── public/            # 公共资源
│   ├── src/               # 源代码
│   │   ├── components/    # React 组件
│   │   │   ├── Charts/        # 图表组件
│   │   │   ├── AnimatedComponents/ # 动画组件
│   │   │   ├── EmbeddingShowcase/ # 向量展示组件
│   │   │   └── ProcessNotification/ # 通知组件
│   │   ├── pages/         # 页面组件
│   │   │   ├── Dashboard/     # 仪表板页面
│   │   │   │   ├── TrainingWorkflow.tsx # 训练工作流
│   │   │   │   ├── ModelComparison.tsx  # 模型对比
│   │   │   │   └── DatasetManagement.tsx # 数据集管理
│   │   │   ├── Experiments/   # 实验页面
│   │   │   └── Analysis/      # 分析页面
│   │   ├── services/      # API 服务
│   │   ├── types/         # TypeScript 类型
│   │   └── utils/         # 工具函数
│   ├── package.json       # Node.js 依赖
│   └── tsconfig.json      # TypeScript 配置
├── docs/                  # 项目文档
│   ├── user_guide.md      # 用户使用指南
│   ├── deployment.md      # 部署指南
│   ├── ORCDF_Evaluation_Guide.md  # ORCDF 评估指南
│   └── cognitive_diagnosis_output_format.md  # 认知诊断输出格式
├── scripts/               # 项目脚本
│   ├── clean_project.py   # 项目清理脚本
│   ├── start_dev.py       # Python 启动脚本
│   └── *.ps1             # PowerShell 脚本
├── start_dev.bat          # Windows 快速启动
└── start_dev.sh           # Linux/macOS 快速启动
```

## 🚀 快速开始

### 环境要求

- **Python**: 3.8+ (推荐 3.9+)
- **Node.js**: 16+ (推荐 18+)
- **npm**: 8+ 或 **yarn**: 1.22+
- **Conda**: 推荐使用 conda 环境管理

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd EduBrain/web_platform/design_platform

# 创建并激活 conda 环境
conda create -n orcdf python=3.9
conda activate orcdf
```

### 2. 后端启动

```bash
# 进入后端目录
cd backend

# 安装 Python 依赖
pip install -r requirements.txt

# 安装深度学习相关依赖
pip install torch torchvision torchaudio
pip install transformers sentence-transformers

# 启动后端服务
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端服务将在 `http://localhost:8000` 启动

### 3. 前端启动

```bash
# 进入前端目录
cd frontend

# 安装 Node.js 依赖
npm install
# 或使用 yarn
yarn install

# 启动前端开发服务器
npm start
# 或使用 yarn
yarn start
```

前端应用将在 `http://localhost:3000` 启动

## 🔧 开发指南

### 🌟 平台功能模块

#### 1. 模型训练工作流
- **数据集选择**: 支持ASSISTments、Junyi Academy、EdNet等数据集
- **数据预处理**: 自动化数据清洗和特征工程
- **描述丰富**: 基于AI的实体描述生成和向量化
- **模型训练**: 支持ORCDF、NeuralCDM等多种认知诊断模型
- **结果分析**: 实时训练监控和性能评估
- **向量可视化**: 高维向量空间的交互式可视化

#### 2. AI集成功能
- **DeepSeek推理**: 集成DeepSeek大语言模型进行智能推理
- **Qwen3向量化**: 使用Qwen3模型生成768维语义向量
- **Prompt工程**: 智能化的提示词模板系统
- **实时生成预览**: 动态展示AI生成的描述内容

#### 3. 数据可视化
- **ECharts图表**: 丰富的数据可视化组件
- **实时监控**: 训练过程的实时状态监控
- **交互式分析**: 支持用户交互的数据探索
- **响应式设计**: 适配各种屏幕尺寸

### 📡 API 文档

后端启动后，可以访问以下地址查看 API 文档：
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### 🗄️ 数据库

项目使用 SQLite 数据库，数据库文件位于：
- `backend/edubrain_platform.db` - 主数据库
- `backend/training_results.db` - 训练结果数据库
- `backend/embeddings.db` - 向量数据库

### ⚙️ 环境变量

在 `backend/.env` 文件中配置环境变量：
```env
# AI模型配置
DEEPSEEK_API_KEY=your_deepseek_api_key
QWEN_MODEL_PATH=path_to_qwen_model

# 数据库配置
DATABASE_URL=sqlite:///./edubrain_platform.db

# 服务配置
DEBUG=True
LOG_LEVEL=INFO
```

## 📦 生产部署

### Docker 部署 (推荐)

```bash
# 构建 Docker 镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看服务状态
docker-compose ps
```

### 手动部署

#### 构建前端应用
```bash
cd frontend
npm run build
# 构建文件将生成在 build/ 目录
```

#### 启动生产服务
```bash
# 后端（生产模式）
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# 使用 Gunicorn (推荐)
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### Nginx 配置示例
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /path/to/frontend/build;
        try_files $uri $uri/ /index.html;
    }

    # API 代理
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 部署注意事项

1. **系统要求**:
   - Python 3.8+ 和 Node.js 16+
   - 至少 4GB RAM (推荐 8GB+)
   - GPU 支持 (可选，用于加速AI推理)

2. **安全配置**:
   - 配置 HTTPS 证书
   - 设置防火墙规则
   - 配置环境变量和密钥

3. **性能优化**:
   - 使用进程管理器 (PM2, systemd)
   - 配置负载均衡
   - 启用 Redis 缓存

4. **监控和日志**:
   - 配置日志轮转
   - 设置性能监控
   - 配置错误报警

## 🛠️ 常用命令

### 后端命令

```bash
# 环境管理
conda activate orcdf                    # 激活环境
pip install -r requirements.txt        # 安装依赖

# 开发服务器
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 数据库操作
python scripts/init_db.py              # 初始化数据库
python scripts/migrate_db.py           # 数据库迁移

# 模型训练
python scripts/train_orcdf.py          # 训练ORCDF模型
python scripts/train_neural_cdm.py     # 训练NeuralCDM模型

# 测试
python -m pytest tests/                # 运行所有测试
python -m pytest tests/test_api.py     # 运行API测试
python -m pytest tests/test_models.py  # 运行模型测试

# 代码质量
black .                                 # 代码格式化
flake8 .                               # 代码检查
mypy .                                 # 类型检查
```

### 前端命令

```bash
# 依赖管理
npm install                            # 安装依赖
npm update                             # 更新依赖
yarn install                           # 使用yarn安装

# 开发服务器
npm start                              # 启动开发服务器
npm run dev                            # 开发模式
yarn start                             # 使用yarn启动

# 构建和部署
npm run build                          # 构建生产版本
npm run build:analyze                  # 构建并分析包大小
npm run preview                        # 预览构建结果

# 测试
npm test                               # 运行测试
npm run test:coverage                  # 运行测试并生成覆盖率报告
npm run test:watch                     # 监听模式运行测试

# 代码质量
npm run lint                           # ESLint检查
npm run lint:fix                       # 自动修复ESLint问题
npm run format                         # Prettier格式化
npm run type-check                     # TypeScript类型检查
```

### 项目管理命令

```bash
# 清理项目
python scripts/clean_project.py        # 清理临时文件和缓存

# 数据集管理
python scripts/download_datasets.py    # 下载数据集
python scripts/preprocess_data.py      # 预处理数据

# 模型管理
python scripts/export_model.py         # 导出训练好的模型
python scripts/benchmark_models.py     # 模型性能基准测试

# 部署相关
docker-compose up -d                   # Docker部署
docker-compose logs -f                 # 查看日志
docker-compose down                    # 停止服务
```

## 🔍 故障排除

### 常见问题及解决方案

#### 1. 环境和依赖问题
```bash
# Python版本不兼容
conda create -n orcdf python=3.9
conda activate orcdf

# 依赖冲突
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall

# Node.js版本问题
nvm install 18
nvm use 18
```

#### 2. 服务启动问题
```bash
# 端口被占用
lsof -i :8000                          # 查看8000端口占用
kill -9 <PID>                          # 终止进程

# 权限问题
sudo chown -R $USER:$USER .            # 修改文件权限
chmod +x start_dev.sh                  # 添加执行权限
```

#### 3. 数据库问题
```bash
# 数据库文件损坏
rm backend/*.db                        # 删除数据库文件
python scripts/init_db.py              # 重新初始化

# 数据库连接错误
sqlite3 backend/edubrain_platform.db ".tables"  # 检查数据库表
```

#### 4. AI模型问题
```bash
# 模型下载失败
export HF_ENDPOINT=https://hf-mirror.com  # 使用镜像源
pip install -U huggingface_hub         # 更新huggingface_hub

# GPU内存不足
export CUDA_VISIBLE_DEVICES=0          # 指定GPU
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512  # 限制内存
```

#### 5. 前端问题
```bash
# 依赖安装失败
rm -rf node_modules package-lock.json  # 清理依赖
npm cache clean --force                # 清理缓存
npm install                            # 重新安装

# 构建失败
npm run build -- --verbose            # 详细构建日志
npm run build -- --max-old-space-size=4096  # 增加内存限制
```

### 📊 性能监控

#### 系统资源监控
```bash
# CPU和内存使用
htop                                   # 实时系统监控
nvidia-smi                             # GPU使用情况

# 磁盘空间
df -h                                  # 磁盘使用情况
du -sh backend/models/                 # 模型文件大小
```

#### 应用性能监控
```bash
# 后端性能
curl http://localhost:8000/health      # 健康检查
curl http://localhost:8000/metrics     # 性能指标

# 数据库性能
sqlite3 backend/edubrain_platform.db ".timer on" ".stats on"
```

### 📝 日志管理

#### 日志位置
- **后端日志**: `backend/logs/app.log`
- **训练日志**: `backend/logs/training.log`
- **错误日志**: `backend/logs/error.log`
- **前端日志**: 浏览器开发者工具 Console

#### 日志配置
```python
# backend/app/core/logging.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

## 📚 相关文档

- 📖 [用户使用指南](docs/user_guide.md) - 详细的用户操作指南
- 🚀 [部署指南](docs/deployment.md) - 生产环境部署说明
- 🧠 [ORCDF评估指南](docs/ORCDF_Evaluation_Guide.md) - ORCDF模型评估方法
- 📋 [认知诊断输出格式](docs/cognitive_diagnosis_output_format.md) - API输出格式说明
- 🔧 [开发者指南](docs/developer_guide.md) - 开发环境配置和代码规范
- 📊 [API文档](http://localhost:8000/docs) - 完整的API接口文档

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 贡献方式
1. 🐛 **报告Bug**: 在Issues中详细描述问题
2. 💡 **功能建议**: 提出新功能或改进建议
3. 📝 **文档改进**: 完善文档和注释
4. 🔧 **代码贡献**: 提交Pull Request

### 开发流程
```bash
# 1. Fork项目并克隆
git clone https://github.com/your-username/EduBrain.git

# 2. 创建功能分支
git checkout -b feature/your-feature-name

# 3. 提交更改
git commit -m "Add: your feature description"

# 4. 推送分支
git push origin feature/your-feature-name

# 5. 创建Pull Request
```

### 代码规范
- **Python**: 遵循PEP 8规范，使用black格式化
- **TypeScript**: 遵循ESLint规则，使用Prettier格式化
- **提交信息**: 使用约定式提交格式

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源协议。

## 🙏 致谢

感谢以下开源项目和研究工作：
- [PyTorch](https://pytorch.org/) - 深度学习框架
- [React](https://reactjs.org/) - 前端框架
- [FastAPI](https://fastapi.tiangolo.com/) - 后端API框架
- [Ant Design](https://ant.design/) - UI组件库
- [ECharts](https://echarts.apache.org/) - 数据可视化库

---

<div align="center">
  <strong>🎓 EduBrain - 让AI赋能教育，让学习更智能 🚀</strong>
</div>