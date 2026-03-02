# EduBrain - 智能教育认知诊断与路径规划系统

## 🎯 项目概述

EduBrain 是一个基于多智能体协同的智能教育系统，集成了认知诊断、学习路径规划、动态知识图谱构建等功能。系统采用现代化的微服务架构，支持多模态数据处理和实时智能分析。

## 🏗️ 系统架构

```
EduBrain/
├── 🌐 web_platform/design_platform/     # 主要Web平台
│   ├── frontend/                         # React前端应用 (端口3000)
│   ├── backend/                          # FastAPI后端服务 (端口8000)
│   └── docs/                            # 平台文档
├── 🤖 AutoGen/                          # AutoGen多智能体系统
│   ├── my-app/                          # AutoGen Studio工作目录 (端口8081)
│   ├── image_understanding/             # 图像理解模块
│   │   └── spark_vision_service.py     # 讯飞星火视觉服务 (端口5001)
│   ├── team.py                          # 智能体团队配置
│   └── collect_dkg_data.py              # DKG数据收集
├── 🧠 crewAI/                           # 新增：CrewAI多智能体协同系统
│   ├── src/edubrain/                    # 核心模块源码
│   │   ├── crew.py                      # 智能体团队定义
│   │   ├── main.py                      # 主程序入口
│   │   ├── agents.py                    # 智能体配置
│   │   ├── tasks.py                     # 任务定义
│   │   ├── tools/                       # 智能工具集
│   │   │   ├── diagnosis_tools.py       # 认知诊断工具
│   │   │   ├── dkg_tools.py            # 知识图谱工具
│   │   │   ├── multimodal_tools.py     # 多模态分析工具
│   │   │   ├── learning_path_planning.py # 学习路径规划
│   │   │   ├── afm_path_planning.py    # AFM模型路径规划
│   │   │   └── integrated_tools.py     # 整合工具集
│   │   └── config/                      # 配置文件
│   ├── models/                          # 预训练模型文件
│   │   ├── mastery_aware_afm_2.5.pth   # AFM模型
│   │   ├── orcdf_diagnosis_*.pkl       # ORCDF诊断模型
│   │   └── *.csv                        # 数据映射文件
│   ├── question/                        # 题目图像资源
│   └── results/                         # 诊断结果输出
├── 📊 DKG/                              # 动态知识图谱服务
│   ├── api_server.py                    # DKG API服务器 (端口8002)
│   ├── dkg_mvp/                         # DKG核心模块
│   └── models/                          # 知识图谱模型
├── 🧠 Cognitive_diagnosis_path_planning/ # 认知诊断实验代码
│   ├── cognitive_diagnosis/             # 认知诊断模型
│   ├── Improved_AFM/                    # 改进的AFM模型
│   ├── data/                            # 实验数据
│   └── tools/                           # 诊断工具
├── 📁 data/                             # 项目数据目录
│   ├── datasets/                        # 数据集
│   ├── processed/                       # 处理后数据
│   └── results/                         # 结果文件
├── 🔧 tools/                            # 工具模块
│   └── CAT/                             # 计算机自适应测试
├── 📜 scripts/                          # 脚本工具
├── 📚 docs/                             # 项目文档
├── 📋 enhanced_multiagent_diagnosis.py  # 增强版多智能体诊断主程序
└── 📋 requirements.txt                  # 项目依赖
```

## 🚀 快速启动

### 🎯 手动启动服务

推荐按以下顺序手动启动各个服务，确保依赖关系正确：

### 📋 环境要求

- Python 3.10+
- Node.js 16+
- Conda (推荐)
- 讯飞星火 API 密钥 (用于图像理解功能)

### 🔧 环境准备

1. **创建 Conda 环境**

```bash
conda create -n edubrain python=3.10
conda activate edubrain
```

2. **安装依赖**

```bash
pip install -r requirements.txt
```

**注意**: 如果需要 GPU 加速，请先安装对应的 PyTorch GPU 版本：

```bash
# 访问 https://pytorch.org/get-started/locally/ 获取适合你CUDA版本的安装命令
# 例如 CUDA 12.1:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
# 然后再安装其他依赖:
pip install -r requirements.txt
```

### 🚀 手动启动服务

**重要**: 请按以下顺序在不同终端窗口中手动启动各个服务，确保依赖关系正确建立。

#### 1️⃣ 启动讯飞星火视觉服务 (端口 5001)

```bash
# 终端1: 启动图像理解服务 (AutoGen依赖)
conda activate edubrain
cd AutoGen/image_understanding
python spark_vision_service.py
```

> ⚠️ **重要**: 此服务必须首先启动，AutoGen 需要依赖它进行图像理解

#### 2️⃣ 启动 DKG 服务 (端口 8002)

```bash
# 终端2: 启动知识图谱服务
conda activate edubrain
cd DKG
python api_server.py
```

#### 3️⃣ 启动 AutoGen Studio (端口 8081)

```bash
# 终端3: 启动多智能体协同平台
conda activate edubrain
cd AutoGen ; autogenstudio ui --port 8081 --appdir ./my-app
```

#### 4️⃣ 启动后端 API 服务 (端口 8000)

```bash
# 终端4: 启动主要后端服务
conda activate edubrain
cd web_platform/design_platform/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 5️⃣ 启动前端 Web 界面 (端口 3000)

```bash
# 终端5: 启动前端界面
conda activate edubrain
cd web_platform/design_platform/frontend
npm install
npm start
```

#### 6️⃣ 启动基于 CrewAI 的多智能体协同系统

```bash
# 终端6: 启动增强版多智能体协同系统（推荐）
conda activate edubrain
python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --correct --verbose
```

### ✅ 启动完成检查

所有服务启动后，可以通过以下地址验证：

- 🌐 前端界面: http://localhost:3000
- 🔧 后端 API 文档: http://localhost:8000/docs
- 🤖 AutoGen Studio: http://localhost:8081
- 📊 DKG 服务: http://localhost:8002
- 👁️ 视觉服务: http://localhost:5001

## 📋 服务端口说明

| 服务             | 端口 | 描述             | 状态检查                   |
| ---------------- | ---- | ---------------- | -------------------------- |
| 前端 Web 界面    | 3000 | React 应用主界面 | http://localhost:3000      |
| 后端 API         | 8000 | FastAPI 服务     | http://localhost:8000/docs |
| AutoGen Studio   | 8081 | 多智能体协同界面 | http://localhost:8081      |
| DKG 服务         | 8002 | 动态知识图谱 API | http://localhost:8002      |
| 讯飞星火视觉服务 | 5001 | 图像理解分析     | http://localhost:5001      |

## ⚠️ 重要说明

### 服务依赖关系

1. **AutoGen Studio** 需要 **讯飞星火视觉服务** 来处理图像理解任务
2. **多智能体系统** 需要 **DKG 服务** 来获取知识图谱数据
3. **前端界面** 通过 **后端 API** 与各个服务通信

### 启动顺序说明

**必须按顺序启动**，确保服务依赖关系正确：

1. **讯飞星火视觉服务** (5001) - AutoGen 的图像理解依赖，必须首先启动
2. **DKG 服务** (8002) - 知识图谱数据源
3. **AutoGen Studio** (8081) - 多智能体协同核心
4. **后端 API** (8000) - Web 服务后端，集成所有 AI 服务
5. **前端界面** (3000) - 用户交互界面

### 🔑 API 配置要求

#### 硅基流动 API (SiliconFlow)

EduBrain 集成了硅基流动的多个 AI 模型，提供强大的 AI 能力：

**支持的功能:**

- 🤖 **智能对话**: 基于 Qwen2.5-7B-Instruct 模型的教师助手
- 🖼️ **多模态分析**: 使用 Qwen2.5-VL-7B-Instruct 进行图像理解
- 📊 **认知诊断**: AI 生成个性化学习诊断报告
- 🎯 **学习路径**: 智能推荐个性化学习计划

**配置方法:**

```bash
# 后端配置 (web_platform/design_platform/backend/app/core/config.py)
SILICONFLOW_API_KEY = "your-api-key-here"
LLM_MODEL = "Qwen/Qwen2.5-7B-Instruct"
LLM_BASE_URL = "https://api.siliconflow.cn/v1/chat/completions"

# 前端配置 (环境变量)
REACT_APP_SILICONFLOW_API_KEY = "your-api-key-here"
REACT_APP_SILICONFLOW_BASE_URL = "https://api.siliconflow.cn/v1/chat/completions"
REACT_APP_SILICONFLOW_MODEL = "Qwen/Qwen2.5-7B-Instruct"
```

#### 讯飞星火 API (iFlytek Spark)

- **配置位置**: `AutoGen/image_understanding/spark_vision_service.py`
- **功能**: AutoGen 多智能体系统的图像理解能力
- **端口**: 5001

#### 环境变量管理

建议创建 `.env` 文件管理敏感配置：

```bash
# .env 文件示例

# 硅基流动API配置 (CrewAI原生模块使用)
SILICONFLOW_API_KEY=sk-your-siliconflow-api-key
SILICON_API_BASE_URL=https://api.siliconflow.cn/v1

# DeepSeek API配置 (增强版多智能体系统使用)
DEEPSEEK_API_KEY=sk-your-deepseek-api-key

# 讯飞星火API配置 (图像理解)
SPARK_API_KEY=your-spark-api-key-here
SPARK_APP_ID=your-app-id-here
SPARK_API_SECRET=your-api-secret-here

# 其他AI模型API密钥 (可选)
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key

# CrewAI配置
CREWAI_DISABLE_TELEMETRY=true
OTEL_SDK_DISABLED=true
```

## 🔧 核心功能

### 1. 🤖 AI 驱动的多智能体协同诊断

**双重多智能体架构：**

#### CrewAI 增强系统

- **增强版架构**: `enhanced_multiagent_diagnosis.py` - 三阶段协同诊断
- **教育分析智能体组**: 调用 AutoGen 团队进行多维度教育信息分析
- **认知诊断智能体**: 基于 ORCDF 模型和语义嵌入的增强诊断
- **学习路径规划智能体**: 结合 AFM 模型的个性化路径生成
- **深度集成**: 整合 AutoGen、DKG、ORCDF、AFM 等多个系统

#### AutoGen 框架

- **传统多智能体**: AutoGen Studio 界面化协同工作
- **讯飞星火视觉**: 图像理解和多模态内容分析 (端口 5001)
- **团队配置**: `team.py` 自定义智能体团队协作模式

### 2. 🧠 智能认知诊断模型

- **ORCDF 模型**: Order-aware Recurrent Cognitive Diagnosis Framework
- **增强 ORCDF**: 结合语义嵌入的改进版本 (`enhanced_orcdf_model.py`)
- **NeuralCDM**: Neural Cognitive Diagnosis Model
- **改进 AFM**: Additive Factor Model 增强版 (`afm_path_planning.py`)
- **多重验证**: 传统统计模型与 AI 语义分析的双重诊断
- **AI 报告生成**: 多种 API 自动生成个性化诊断报告
- **多维度分析**: 知识点掌握度、学习能力、认知状态

### 3. 📊 AI 增强的动态知识图谱

- **智能构建**: AI 辅助分析知识点关系
- **图神经网络**: 深度学习驱动的图分析
- **实时更新**: 基于学习数据动态调整
- **智能推理**: LLM 驱动的知识关联发现

### 4. 🖼️ 多模态 AI 内容分析

- **图像识别**: Qwen2.5-VL-7B-Instruct 多模态模型
- **LaTeX 提取**: 自动识别和转换数学公式
- **OCR 集成**: 文本、图像、音频智能解析
- **教学内容理解**: AI 分析各种教学材料

### 5. 👨‍🏫 AI 教师助手系统

- **智能对话**: 基于硅基流动 API 的专业教学咨询
- **流式响应**: 实时 AI 对话体验
- **数据分析**: AI 辅助解读学生学习数据
- **内容生成**: 自动生成教学材料和评估内容

## 📊 数据集支持

系统支持多种教育数据集：

- ASSISTments 数据集
- KDD Cup 教育数据
- 自定义学习记录数据

## 📈 性能监控

系统提供实时性能监控：

- CPU、内存、磁盘使用率
- API 响应时间
- 模型训练进度
- 智能体执行状态

## 🔐 安全配置

1. **环境变量配置** (`.env`文件)

```env
# 硅基流动API配置 (主要AI服务)
SILICONFLOW_API_KEY=sk-your-siliconflow-api-key
LLM_MODEL=Qwen/Qwen2.5-7B-Instruct
LLM_BASE_URL=https://api.siliconflow.cn/v1/chat/completions

# 讯飞星火API配置 (图像理解)
SPARK_API_KEY=your_spark_api_key
SPARK_APP_ID=your_spark_app_id
SPARK_API_SECRET=your_spark_api_secret

# 其他AI模型API密钥 (可选)
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key

# 数据库配置
DATABASE_URL=sqlite:///./edubrain.db

# 安全配置
SECRET_KEY=your_secret_key

# 前端环境变量
REACT_APP_SILICONFLOW_API_KEY=sk-your-siliconflow-api-key
REACT_APP_SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1/chat/completions
REACT_APP_SILICONFLOW_MODEL=Qwen/Qwen2.5-7B-Instruct
```

## 📚 相关文档

- **[CrewAI 部署指南](docs/CREWAI_DEPLOYMENT.md)** - CrewAI 多智能体系统详细部署说明
- **[CrewAI 使用指南](docs/CREWAI_USAGE_GUIDE.md)** - CrewAI 系统完整使用教程
- **[硅基流动 API 指南](docs/SILICONFLOW_API_GUIDE.md)** - 硅基流动 API 接入说明
- **[部署指南](DEPLOYMENT.md)** - 完整系统部署文档
- **[API 文档](http://localhost:8000/docs)** - 在线 API 接口文档

## 📚 API 文档

启动后端服务后，访问以下地址查看 API 文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 🔗 主要 API 端点

#### 硅基流动 AI 服务

- `POST /api/v1/llm/diagnosis` - AI 生成认知诊断报告
- `POST /api/v1/llm/diagnosis/stream` - 流式 AI 诊断报告
- `POST /api/v1/teacher-assistant/chat` - AI 教师助手对话
- `POST /api/v1/multimodal/analyze` - 多模态内容分析

#### 认知诊断服务

- `POST /api/v1/cognitive-diagnosis/diagnose` - 执行认知诊断
- `GET /api/v1/cognitive-diagnosis/result/{student_id}` - 获取诊断结果

#### 多智能体服务

- `POST /api/multiagent/execute` - 启动多智能体诊断
- `GET /api/multiagent/status/{execution_id}` - 查询执行状态

#### 学习路径规划

- `POST /api/v1/learning-path/generate` - 生成学习路径
- `GET /api/v1/learning-path/{student_id}` - 获取学习路径

### 🎯 AI 功能特色

#### 多智能体协同系统

- **三阶段智能体协同**: 教育分析 → 认知诊断 → 路径规划
- **多架构融合**: AutoGen + ORCDF + AFM
- **语义增强**: 结合传统模型与现代语义分析
- **实时流式输出**: 支持任务执行进度实时监控
- **模块化工具集**: 可独立调用各个分析工具

#### 通用 AI 功能

- **实时流式响应**: 支持流式 AI 对话和报告生成
- **多模态分析**: 图像+文本的智能理解
- **个性化推荐**: 基于 AI 的学习路径规划
- **智能诊断**: AI 驱动的认知状态分析
