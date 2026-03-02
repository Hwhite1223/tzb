# CrewAI 多智能体系统部署指南

## 📋 概述

EduBrain 项目集成了两套 CrewAI 多智能体系统：

1. **增强版系统** (`enhanced_multiagent_diagnosis.py`) - 推荐使用
2. **原生 CrewAI 模块** (`crewAI/src/edubrain/`) - 标准 CrewAI 项目结构

## 🚀 增强版系统部署 (推荐)

### 特性

- 三阶段智能体协同：教育分析 → 认知诊断 → 路径规划
- 集成 AutoGen、DKG、ORCDF、AFM 等多个子系统
- 使用 DeepSeek V3 提供强大的 AI 推理能力
- 支持语义嵌入增强诊断

### 环境配置

```bash
# 必需的API密钥
export DEEPSEEK_API_KEY="sk-your-deepseek-api-key"
export SILICONFLOW_API_KEY="sk-your-siliconflow-api-key"

# 可选配置
export CREWAI_DISABLE_TELEMETRY=true
export OTEL_SDK_DISABLED=true
```

### 快速启动

```bash
# 1. 激活环境
conda activate edubrain

# 2. 确保依赖服务运行
# - DKG服务 (端口8002)
# - 讯飞星火视觉服务 (端口5001)

# 3. 运行增强诊断
python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --correct --verbose
```

### 系统架构

```
增强版系统架构:
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  教育分析智能体组  │───▶│  认知诊断智能体   │───▶│  学习路径规划智能体 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ AutoGen团队协作  │    │ ORCDF+嵌入诊断   │    │ AFM增强路径规划  │
│ 语义嵌入处理     │    │ 多重验证机制     │    │ 个性化推荐      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🏗️ 原生 CrewAI 模块部署

### 特性

- 标准 CrewAI 项目结构
- 模块化智能体设计
- 专业工具集集成
- 支持多种 AI 模型

### 目录结构

```
crewAI/
├── src/edubrain/
│   ├── crew.py                 # 智能体团队定义
│   ├── main.py                 # 主程序入口
│   ├── agents.py               # 智能体配置
│   ├── tasks.py                # 任务定义
│   ├── tools/                  # 工具集
│   │   ├── diagnosis_tools.py  # 认知诊断工具
│   │   ├── dkg_tools.py       # 知识图谱工具
│   │   ├── multimodal_tools.py # 多模态分析工具
│   │   └── ...
│   └── config/                 # 配置文件
├── models/                     # 预训练模型
├── question/                   # 题目资源
└── results/                    # 结果输出
```

### 启动方式

```bash
# 方式1: 使用模块方式
cd crewAI/src
python -m edubrain.main --student_id 73963 --problem_id 75631

# 方式2: 直接运行
cd crewAI/src/edubrain
python main.py --student_id 73963 --problem_id 75631
```

## 🔧 工具集说明

### 集成工具 (integrated_tools.py)

- `call_autogen_education_analysis_team`: 调用 AutoGen 教育分析团队
- `process_semantic_embeddings_robust`: 语义嵌入处理

### 诊断工具 (enhanced_orcdf_model.py)

- `run_enhanced_orcdf_diagnosis`: 增强 ORCDF 认知诊断

### 路径规划工具 (afm_path_planning.py)

- `generate_afm_enhanced_learning_path`: AFM 增强学习路径生成
- `get_afm_system_info_with_mapping`: 获取 AFM 系统信息

### 学习路径工具 (learning_path_planning.py)

- `generate_learning_path`: 基础学习路径生成

## 📊 监控和日志

### 执行日志

增强版系统会生成详细的执行日志：

```
[AGENT] [HH:MM:SS] 教育分析智能体组: 开始AutoGen团队协作分析
   [TOOL] Tool: call_autogen_education_analysis_team
   [INFO] 成功获取教育分析结果
[AGENT] [HH:MM:SS] 认知诊断智能体: 开始增强ORCDF诊断
   [TOOL] Tool: run_enhanced_orcdf_diagnosis
   [INFO] 诊断置信度: 0.85
[DONE] [HH:MM:SS] 学习路径规划智能体: 完成个性化路径生成
```

### 结果文件

诊断结果自动保存到 `results/` 目录：

```json
{
  "timestamp": "2024-01-15T10:30:00",
  "inputs": {
    "student_id": "73963",
    "problem_id": "75631"
  },
  "execution_time": 45.2,
  "diagnosis_result": "...",
  "system_type": "enhanced_autogen_multiagent_architecture"
}
```

## 🚨 故障排除

### 常见问题

1. **API 密钥错误**

   ```bash
   [ERROR] Please set environment variable DEEPSEEK_API_KEY
   ```

   解决：确保设置了正确的 API 密钥

2. **依赖服务未启动**

   ```bash
   [ERROR] DKG service not accessible at http://localhost:8002
   ```

   解决：先启动 DKG 服务

3. **模型文件缺失**
   ```bash
   [ERROR] ORCDF model file not found
   ```
   解决：确保模型文件在 `crewAI/models/` 目录下

### 调试模式

```bash
# 启用详细日志
python enhanced_multiagent_diagnosis.py --student_id 73963 --problem_id 75631 --verbose

# 禁用遥测（提高性能）
export CREWAI_DISABLE_TELEMETRY=true
export OTEL_SDK_DISABLED=true
```

## 🔄 系统选择建议

### 推荐使用增强版系统的场景：

- 需要高精度的认知诊断
- 要求多系统集成
- 需要语义增强分析
- 对结果准确性要求高

### 推荐使用原生 CrewAI 的场景：

- 标准的多智能体任务
- 需要模块化开发
- 自定义智能体行为
- 学习 CrewAI 框架

## 🔗 相关文档

- [主要 README](../README.md) - 完整系统概述
- [部署指南](../DEPLOYMENT.md) - 整体部署说明
- [API 文档](http://localhost:8000/docs) - 在线 API 文档
