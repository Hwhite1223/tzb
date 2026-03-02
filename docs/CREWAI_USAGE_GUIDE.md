# CrewAI 多智能体系统使用指南

## 🎯 系统概述

EduBrain 集成了两套 CrewAI 多智能体认知诊断系统：

### 🚀 增强版系统 (推荐)

- **文件**: `enhanced_multiagent_diagnosis.py`
- **特色**: 三阶段智能体协同，集成多个子系统
- **模型**: DeepSeek V3 + AutoGen + ORCDF + AFM
- **优势**: 高精度诊断，语义增强分析

### 🏗️ 原生 CrewAI 模块

- **目录**: `crewAI/src/edubrain/`
- **特色**: 标准 CrewAI 项目结构，模块化设计
- **模型**: SiliconFlow API + 多种开源模型
- **优势**: 标准化开发，易于扩展

## 🚀 快速开始

### 环境准备

```bash
# 1. 创建并激活环境
conda create -n edubrain python=3.10
conda activate edubrain

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.template .env
# 编辑 .env 文件，添加API密钥
```

### API 密钥配置

```bash
# .env 文件中添加以下配置:

# 增强版系统 (推荐)
DEEPSEEK_API_KEY=sk-your-deepseek-key

# 原生CrewAI模块
SILICONFLOW_API_KEY=sk-your-siliconflow-key

# 图像理解服务
SPARK_API_KEY=your-spark-key
SPARK_APP_ID=your-app-id
SPARK_API_SECRET=your-secret

# CrewAI框架
CREWAI_DISABLE_TELEMETRY=true
OTEL_SDK_DISABLED=true
```

## 🔧 使用方法

### 方法 1: 增强版系统 (推荐)

```bash
# 基础诊断
python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --correct --verbose

# 错误回答诊断
python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 46806 --incorrect

# 详细日志模式
python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --verbose
```

#### 参数说明

- `--student_id`: 学生 ID (必需)
- `--problem_id`: 题目 ID (必需)
- `--correct`: 学生答题正确
- `--incorrect`: 学生答题错误
- `--verbose`: 显示详细执行日志

### 方法 2: 原生 CrewAI 模块

```bash
# 进入模块目录
cd crewAI/src

# 运行诊断
python -m edubrain.main --student_id 73963 --problem_id 75631

# 或直接运行
cd edubrain
python main.py --student_id 73963 --problem_id 75631
```

### 方法 3: Python API 调用

```python
import asyncio
from enhanced_multiagent_diagnosis import EnhancedMultiAgentSystem

async def run_diagnosis():
    # 创建系统实例
    system = EnhancedMultiAgentSystem()

    # 准备输入
    inputs = {
        "student_id": "73963",
        "problem_id": "75631",
        "correct": True
    }

    # 运行诊断
    result = await system.run_diagnosis(inputs)
    return result

# 运行
result = asyncio.run(run_diagnosis())
print(result)
```

## 🏗️ 系统架构

### 增强版系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                  增强版多智能体协同系统                        │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  教育分析智能体组  │  │  认知诊断智能体   │  │  学习路径规划智能体 │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│  🔧 工具集成层                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │ AutoGen团队协作  │  │ ORCDF增强诊断    │  │ AFM路径规划     │ │
│  │ 语义嵌入处理     │  │ 多重验证机制     │  │ 个性化推荐      │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│  📊 数据服务层                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │ DKG知识图谱     │  │ 讯飞星火视觉     │  │ 学生行为数据     │ │
│  │ (端口8002)      │  │ (端口5001)      │  │                │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### 工作流程

1. **教育分析阶段**

   - 调用 AutoGen 多智能体团队
   - 获取学生、题目、技能描述
   - 进行语义嵌入处理

2. **认知诊断阶段**

   - 运行增强 ORCDF 模型
   - 结合语义嵌入数据
   - 生成认知状态评估

3. **路径规划阶段**
   - 基于诊断结果
   - 调用 AFM 增强模型
   - 生成个性化学习路径

## 🛠️ 工具说明

### 集成工具 (integrated_tools.py)

#### `call_autogen_education_analysis_team`

调用 AutoGen 教育分析智能体团队，获取多维度分析结果。

```python
result = call_autogen_education_analysis_team("73963", "75631")
# 返回包含学生描述、题目描述、技能描述的JSON
```

#### `process_semantic_embeddings_robust`

处理语义嵌入，生成向量表示。

```python
embeddings = process_semantic_embeddings_robust("73963", "75631")
# 返回语义嵌入向量和相似性分析
```

### 诊断工具 (enhanced_orcdf_model.py)

#### `run_enhanced_orcdf_diagnosis`

运行增强版 ORCDF 认知诊断模型。

```python
diagnosis = run_enhanced_orcdf_diagnosis(
    student_id="73963",
    problem_id="75631",
    embedding_data_json=embeddings,
    additional_info="correct"
)
# 返回认知诊断结果
```

### 路径规划工具 (afm_path_planning.py)

#### `generate_afm_enhanced_learning_path`

生成基于 AFM 模型的学习路径。

```python
learning_path = generate_afm_enhanced_learning_path("73963", "75631")
# 返回个性化学习路径推荐
```

## 📊 结果解析

### 输出格式

诊断完成后，系统会生成包含以下信息的 JSON 结果：

```json
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "inputs": {
    "student_id": "73963",
    "problem_id": "75631",
    "correct": true
  },
  "execution_time": 45.2,
  "execution_log": [
    {
      "timestamp": "...",
      "step_type": "AGENT_START",
      "agent": "教育分析智能体组",
      "description": "开始AutoGen团队协作分析",
      "tool_name": "call_autogen_education_analysis_team"
    }
  ],
  "diagnosis_result": "综合诊断结果...",
  "status": "success",
  "system_type": "enhanced_autogen_multiagent_architecture"
}
```

### 结果文件

结果自动保存到 `results/` 目录，文件名格式：

```
enhanced_autogen_multiagent_{student_id}_{problem_id}_{timestamp}.json
```

## 🚨 故障排除

### 常见问题

1. **API 密钥错误**

   ```
   [ERROR] Please set environment variable DEEPSEEK_API_KEY
   ```

   **解决**: 在 `.env` 文件中设置正确的 API 密钥

2. **依赖服务未启动**

   ```
   [ERROR] DKG service not accessible at http://localhost:8002
   ```

   **解决**: 按照 README.md 顺序启动依赖服务

3. **模型文件缺失**

   ```
   [ERROR] ORCDF model file not found
   ```

   **解决**: 确保模型文件在 `crewAI/models/` 目录下

4. **CrewAI 导入错误**
   ```
   ModuleNotFoundError: No module named 'crewai'
   ```
   **解决**: 重新安装依赖
   ```bash
   pip install crewai==0.148.0 crewai-tools==0.55.0
   ```

### 调试模式

启用详细日志进行调试：

```bash
# 环境变量方式
export CREWAI_LOG_LEVEL=DEBUG

# 运行时参数
python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --verbose
```

### 性能优化

```bash
# 禁用遥测（提高性能）
export CREWAI_DISABLE_TELEMETRY=true
export OTEL_SDK_DISABLED=true

# 限制GPU内存使用
export CUDA_VISIBLE_DEVICES=0
```

## 📈 最佳实践

1. **首次使用建议**

   - 使用增强版系统
   - 启用 verbose 模式观察执行过程
   - 检查所有依赖服务状态

2. **生产环境部署**

   - 配置适当的超时时间
   - 设置错误重试机制
   - 监控 API 使用量

3. **性能优化**

   - 使用 GPU 加速（如果可用）
   - 缓存常用模型结果
   - 批量处理多个学生

4. **错误处理**
   - 始终检查返回状态
   - 保存执行日志用于调试
   - 设置合理的 fallback 机制

## 🔗 相关文档

- [项目 README](../README.md) - 完整系统概述
- [部署指南](../docs/CREWAI_DEPLOYMENT.md) - 详细部署说明
- [API 文档](http://localhost:8000/docs) - 在线 API 参考
