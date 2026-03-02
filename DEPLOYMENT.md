# EduBrain 部署指南

## 📋 部署前检查清单

### 系统要求

- [ ] Windows 10/11 或 Linux/macOS
- [ ] Python 3.10+
- [ ] Node.js 16+
- [ ] Conda/Miniconda
- [ ] 至少 8GB RAM
- [ ] 至少 10GB 可用磁盘空间
- [ ] GPU (可选，用于模型训练加速)

### 必需的 API 密钥

- [ ] **DeepSeek API Key** (推荐 - 用于增强 CrewAI 系统)
- [ ] **SiliconFlow API Key** (用于原生 CrewAI 模块)
- [ ] **讯飞星火 API** (用于图像理解)
  - [ ] SPARK_API_KEY
  - [ ] SPARK_APP_ID
  - [ ] SPARK_API_SECRET
- [ ] OpenAI API Key (可选)
- [ ] Anthropic API Key (可选)
- [ ] Azure OpenAI (可选)

## 🚀 快速部署

### 1. 环境准备

```bash
# 创建Conda环境
conda create -n edubrain python=3.10
conda activate edubrain

# 安装依赖
# 如果需要GPU加速，请先安装PyTorch GPU版本
# 访问 https://pytorch.org/get-started/locally/ 获取适合你CUDA版本的安装命令
# 例如 CUDA 12.1: pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

pip install -r requirements.txt
```

### 2. 环境配置

```bash
# 复制环境配置模板
cp .env.template .env

# 编辑.env文件，填入API密钥和配置
notepad .env  # Windows
# 或
nano .env     # Linux/macOS
```

**重要环境变量配置：**

```bash
# CrewAI 增强系统配置
DEEPSEEK_API_KEY=sk-your-deepseek-api-key
CREWAI_DISABLE_TELEMETRY=true
OTEL_SDK_DISABLED=true

# 硅基流动API配置
SILICONFLOW_API_KEY=sk-your-siliconflow-api-key
SILICON_API_BASE_URL=https://api.siliconflow.cn/v1

# 讯飞星火配置
SPARK_API_KEY=your-spark-api-key
SPARK_APP_ID=your-spark-app-id
SPARK_API_SECRET=your-spark-api-secret
```

### 3. 数据库初始化

```bash
# 进入后端目录
cd web_platform/design_platform/backend

# 运行数据库迁移
python -m alembic upgrade head

# 创建初始数据 (可选)
python scripts/init_data.py
```

### 4. 前端构建

```bash
# 进入前端目录
cd web_platform/design_platform/frontend

# 安装依赖
npm install

# 构建生产版本 (可选)
npm run build
```

### 5. 启动服务

请按照 README.md 中的说明手动启动各个服务：

```bash
# 按顺序在不同终端中启动服务
# 详细步骤请参考README.md的"手动启动服务"部分
```

## 🔧 手动启动服务

### 1. AutoGen Studio

```bash
conda activate edubrain
autogenstudio ui --port 8081 --appdir ./my-app
```

### 2. Spark 视觉服务

```bash
cd AutoGen/image_understanding
python spark_vision_service.py
```

### 3. DKG 服务

```bash
cd DKG
python api_server.py
```

### 4. 后端 API 服务

```bash
cd web_platform/design_platform/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. 前端服务

```bash
cd web_platform/design_platform/frontend
npm start
```

### 6. CrewAI 多智能体系统

#### 选项 A：增强版 CrewAI 系统（推荐）

```bash
# 启动增强版多智能体诊断系统
conda activate edubrain
python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --correct --verbose
```

#### 选项 B：原生 CrewAI 模块

```bash
# 使用原生CrewAI模块
conda activate edubrain
cd crewAI/src
python -m edubrain.main --student_id 73963 --problem_id 75631
```

python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --correct --verbose

````

## 🐳 Docker 部署 (可选)

### 构建镜像

```bash
# 构建后端镜像
docker build -t edubrain-backend ./web_platform/design_platform/backend

# 构建前端镜像
docker build -t edubrain-frontend ./web_platform/design_platform/frontend
````

### 使用 Docker Compose

```bash
docker-compose up -d
```

## 🌐 生产环境部署

### 1. 反向代理配置 (Nginx)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 后端API
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # AutoGen Studio
    location /autogen/ {
        proxy_pass http://localhost:8081/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### 2. 系统服务配置 (systemd)

创建服务文件：

```bash
# /etc/systemd/system/edubrain-backend.service
[Unit]
Description=EduBrain Backend API
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/EduBrain/web_platform/design_platform/backend
Environment=PATH=/path/to/conda/envs/edubrain/bin
Environment=DEEPSEEK_API_KEY=your-deepseek-key
Environment=SILICONFLOW_API_KEY=your-siliconflow-key
Environment=CREWAI_DISABLE_TELEMETRY=true
ExecStart=/path/to/conda/envs/edubrain/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

**CrewAI 服务配置：**

```bash
# /etc/systemd/system/edubrain-crewai.service
[Unit]
Description=EduBrain CrewAI Multi-Agent System
After=network.target edubrain-dkg.service

[Service]
Type=oneshot
User=your-user
WorkingDirectory=/path/to/EduBrain
Environment=PATH=/path/to/conda/envs/edubrain/bin
Environment=DEEPSEEK_API_KEY=your-deepseek-key
Environment=CREWAI_DISABLE_TELEMETRY=true
Environment=OTEL_SDK_DISABLED=true
ExecStart=/path/to/conda/envs/edubrain/bin/python enhanced_multiagent_diagnosis.py --student_id %i --problem_id %I
RemainAfterExit=no

[Install]
WantedBy=multi-user.target
```

启用服务：

```bash
sudo systemctl enable edubrain-backend
sudo systemctl start edubrain-backend
sudo systemctl enable edubrain-crewai
```

### 3. 数据库配置

生产环境建议使用 PostgreSQL：

```bash
# 安装PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# 创建数据库和用户
sudo -u postgres createdb edubrain
sudo -u postgres createuser edubrain_user

# 更新.env文件
DATABASE_URL=postgresql://edubrain_user:password@localhost/edubrain
```

## 📊 监控和日志

### 1. 日志配置

确保日志目录存在：

```bash
mkdir -p logs
```

### 2. 性能监控

手动检查各服务状态：

```bash
# 检查各服务是否正常运行
curl http://localhost:3000  # 前端
curl http://localhost:8000/docs  # 后端API
curl http://localhost:8081  # AutoGen Studio
curl http://localhost:8002  # DKG服务
curl http://localhost:5001  # 视觉服务
```

### 3. 健康检查端点

- 后端健康检查: `http://localhost:8000/health`
- 前端健康检查: `http://localhost:3000`

## 🔒 安全配置

### 1. 防火墙设置

```bash
# 只开放必要端口
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 22
sudo ufw enable
```

### 2. SSL 证书配置

```bash
# 使用Let's Encrypt
sudo certbot --nginx -d your-domain.com
```

### 3. 环境变量安全

- 不要在代码中硬编码敏感信息
- 使用强密码和密钥
- 定期轮换 API 密钥

## 🔄 更新和维护

### 1. 代码更新

```bash
git pull origin main
pip install -r requirements.txt
npm install  # 在frontend目录
```

### 2. 数据库迁移

```bash
cd web_platform/design_platform/backend
python -m alembic upgrade head
```

### 3. 服务重启

```bash
# 手动停止各服务 (Ctrl+C 在各个终端中)
# 然后按照README.md的顺序重新启动各服务
```

## 🆘 故障排除

### 常见问题

1. **端口被占用**

   ```bash
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   ```

2. **依赖安装失败**

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt --force-reinstall
   ```

3. **CrewAI API 密钥错误**

   ```bash
   # 检查环境变量
   echo $DEEPSEEK_API_KEY
   echo $SILICONFLOW_API_KEY

   # 确保API密钥格式正确
   export DEEPSEEK_API_KEY="sk-your-actual-key"
   ```

4. **CrewAI 模块导入失败**

   ```bash
   # 检查路径
   python -c "import sys; print(sys.path)"

   # 确保CrewAI模块在Python路径中
   export PYTHONPATH="${PYTHONPATH}:/path/to/EduBrain/crewAI/src"
   ```

5. **多智能体执行失败**

   ```bash
   # 检查依赖服务状态
   curl http://localhost:8002/health  # DKG服务
   curl http://localhost:5001/health  # 视觉服务

   # 启动增强诊断时使用详细模式
   python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --verbose
   ```

6. **模型文件缺失**

   ```bash
   # 检查模型文件
   ls -la crewAI/models/

   # 确保ORCDF和AFM模型文件存在
   # orcdf_diagnosis_Assist0910_seed0_new.pkl
   # mastery_aware_afm_2.5.pth
   ```

7. **数据库连接失败**

   - 检查数据库服务是否运行
   - 验证连接字符串
   - 检查防火墙设置

8. **前端构建失败**
   ```bash
   rm -rf node_modules package-lock.json
   npm install
   npm run build
   ```

### 日志查看

```bash
# 查看服务日志
tail -f logs/backend.log
tail -f logs/frontend.log
tail -f logs/autogen.log
```

## 📞 技术支持

如遇到部署问题，请：

1. 检查日志文件
2. 运行状态检查脚本
3. 查看 GitHub Issues
4. 联系技术支持团队
