#!/bin/bash
# quick_cleanup.sh - 快速项目整理脚本

echo "🚀 开始快速项目整理..."

# 1. 创建目录结构
echo "📁 创建目录结构..."
mkdir -p data/{datasets,processed,results}
mkdir -p cognitive_diagnosis/{models,utils,experiments}
mkdir -p recommendation/{afm_original,afm_improved,integration,evaluation}
mkdir -p path_planning/{dependency,algorithms,optimization}
mkdir -p simulation/{environments,agents}
mkdir -p web_platform tools docs/{api,tutorials} configs scripts tests

# 2. 移动文件（安全移动，避免覆盖）
echo "📦 移动文件..."

# 数据文件
if [ -d "datasets" ] && [ ! -d "data/datasets/Assist0910" ]; then
    echo "移动 datasets -> data/"
    mv datasets data/ 2>/dev/null || echo "datasets移动失败"
fi

# 认知诊断
if [ -d "inscd" ] && [ ! -d "cognitive_diagnosis/models/inscd" ]; then
    echo "移动 inscd -> cognitive_diagnosis/models/"
    mv inscd cognitive_diagnosis/models/ 2>/dev/null || echo "inscd移动失败"
fi

# 推荐系统
if [ -d "AFM" ] && [ ! -d "recommendation/afm_original/AFM.py" ]; then
    echo "移动 AFM -> recommendation/afm_original/"
    mv AFM recommendation/afm_original/ 2>/dev/null || echo "AFM移动失败"
fi

if [ -d "AFM_szy" ] && [ ! -d "recommendation/afm_improved/run.py" ]; then
    echo "移动 AFM_szy -> recommendation/afm_improved/"
    mv AFM_szy recommendation/afm_improved/ 2>/dev/null || echo "AFM_szy移动失败"
fi

# 仿真环境
if [ -d "EduSim" ] && [ ! -d "simulation/environments/EduSim" ]; then
    echo "移动 EduSim -> simulation/environments/"
    mv EduSim simulation/environments/ 2>/dev/null || echo "EduSim移动失败"
fi

if [ -d "LearningPathSimulator" ] && [ ! -d "simulation/LearningPathSimulator" ]; then
    echo "移动 LearningPathSimulator -> simulation/"
    mv LearningPathSimulator simulation/ 2>/dev/null || echo "LearningPathSimulator移动失败"
fi

# Web平台
if [ -d "design_platform" ] && [ ! -d "web_platform/backend" ]; then
    echo "移动 design_platform -> web_platform/"
    mv design_platform web_platform/design_platform 2>/dev/null || echo "design_platform移动失败"
fi

# 工具
if [ -d "CAT" ] && [ ! -d "tools/CAT" ]; then
    echo "移动 CAT -> tools/"
    mv CAT tools/ 2>/dev/null || echo "CAT移动失败"
fi

# 3. 移动结果文件
echo "📊 移动结果文件..."
find . -maxdepth 1 -name "*.json" -exec mv {} data/results/ \; 2>/dev/null || true
find . -maxdepth 1 -name "*.pkl" -exec mv {} data/results/ \; 2>/dev/null || true

# 4. 复制关键脚本
echo "📝 复制关键脚本..."
if [ -f "exp_orcdf.py" ]; then
    cp exp_orcdf.py cognitive_diagnosis/train_orcdf.py
    echo "复制 exp_orcdf.py -> cognitive_diagnosis/train_orcdf.py"
fi

if [ -f "knowledge_dependency_mining.py" ]; then
    mv knowledge_dependency_mining.py path_planning/dependency_mining.py
    echo "移动 knowledge_dependency_mining.py -> path_planning/dependency_mining.py"
fi

# 5. 创建__init__.py文件
echo "🐍 创建__init__.py文件..."
touch cognitive_diagnosis/__init__.py
touch cognitive_diagnosis/models/__init__.py
touch recommendation/__init__.py
touch recommendation/afm_improved/__init__.py
touch path_planning/__init__.py
touch simulation/__init__.py
touch tools/__init__.py

# 6. 清理wandb日志（保留最新5个）
echo "🧹 清理wandb日志..."
if [ -d "wandb" ]; then
    cd wandb
    # 保留最新的5个offline-run目录
    ls -t offline-run-* 2>/dev/null | tail -n +6 | xargs rm -rf 2>/dev/null || true
    cd ..
fi

# 7. 创建项目结构说明文件
echo "📋 创建项目结构说明..."
cat > PROJECT_STRUCTURE.md << 'EOF'
# EduBrain 项目结构

## 📁 目录结构

```
EduBrain/
├── 📊 data/                          # 数据模块
│   ├── datasets/                     # 原始数据集
│   ├── processed/                    # 处理后的数据
│   └── results/                      # 实验结果
│
├── 🧠 cognitive_diagnosis/           # 认知诊断模块
│   ├── models/                       # 认知诊断模型
│   │   └── inscd/                   # ORCDF等模型
│   ├── utils/                       # 工具函数
│   └── train_orcdf.py               # ORCDF训练脚本
│
├── 🎲 recommendation/                # 推荐系统模块
│   ├── afm_original/                # 原始AFM实现
│   ├── afm_improved/                # 改进的AFM实现
│   ├── integration/                 # 认知诊断集成
│   └── evaluation/                  # 评估分析
│
├── 🛤️ path_planning/                 # 学习路径规划模块
│   ├── dependency/                  # 知识点依赖分析
│   ├── algorithms/                  # 路径规划算法
│   └── optimization/                # 路径优化
│
├── 🎮 simulation/                    # 仿真环境模块
│   ├── environments/                # 仿真环境
│   │   └── EduSim/                 # 教育仿真框架
│   ├── LearningPathSimulator/       # 学习路径仿真器
│   └── agents/                      # 智能体
│
├── 🌐 web_platform/                  # Web平台模块
│   └── design_platform/            # 设计平台
│
├── 🔧 tools/                         # 工具模块
│   └── CAT/                         # 计算机自适应测试
│
├── 📚 docs/                          # 文档
│   ├── api/                         # API文档
│   └── tutorials/                   # 教程
│
├── 📋 configs/                       # 配置文件
├── 🚀 scripts/                       # 脚本工具
└── 🧪 tests/                         # 测试代码
```

## 🔄 主要工作流程

1. **认知诊断**: `cognitive_diagnosis/train_orcdf.py`
2. **推荐系统**: `recommendation/afm_improved/run.py`
3. **路径规划**: `path_planning/dependency_mining.py`
4. **集成分析**: `recommendation/afm_improved/cognitive_afm_integration.py`

## 📝 重要说明

- 原始文件保留在根目录，新结构中的文件是副本或移动后的文件
- ORCDF训练脚本同时存在于根目录和cognitive_diagnosis目录
- 所有结果文件已移动到data/results/目录
EOF

echo "✅ 快速整理完成！"
echo ""
echo "📋 整理总结："
echo "  ✅ 创建了新的目录结构"
echo "  ✅ 移动了主要模块文件"
echo "  ✅ 清理了结果文件"
echo "  ✅ 创建了__init__.py文件"
echo "  ✅ 清理了wandb日志"
echo "  ✅ 创建了项目结构说明"
echo ""
echo "🎯 下一步："
echo "  1. 检查ORCDF训练是否正常运行"
echo "  2. 更新导入路径（如需要）"
echo "  3. 测试核心功能"
echo ""
echo "📁 新的项目结构请查看 PROJECT_STRUCTURE.md"
