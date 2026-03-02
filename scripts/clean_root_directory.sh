#!/bin/bash
# clean_root_directory.sh - 清理根目录脚本

echo "🧹 开始清理根目录..."

# 创建必要的目录
mkdir -p docs/project_docs
mkdir -p docs/papers
mkdir -p docs/images
mkdir -p scripts/utilities
mkdir -p data/temp

echo "📁 移动文档文件..."

# 移动项目文档到docs/project_docs/
if [ -f "EXECUTION_PLAN.md" ]; then
    mv EXECUTION_PLAN.md docs/project_docs/
    echo "移动: EXECUTION_PLAN.md -> docs/project_docs/"
fi

if [ -f "IMMEDIATE_CLEANUP_ACTIONS.md" ]; then
    mv IMMEDIATE_CLEANUP_ACTIONS.md docs/project_docs/
    echo "移动: IMMEDIATE_CLEANUP_ACTIONS.md -> docs/project_docs/"
fi

if [ -f "NEXT_STEPS_GUIDE.md" ]; then
    mv NEXT_STEPS_GUIDE.md docs/project_docs/
    echo "移动: NEXT_STEPS_GUIDE.md -> docs/project_docs/"
fi

if [ -f "PROJECT_CLEANUP_PLAN.md" ]; then
    mv PROJECT_CLEANUP_PLAN.md docs/project_docs/
    echo "移动: PROJECT_CLEANUP_PLAN.md -> docs/project_docs/"
fi

if [ -f "PROJECT_CLEANUP_REPORT.md" ]; then
    mv PROJECT_CLEANUP_REPORT.md docs/project_docs/
    echo "移动: PROJECT_CLEANUP_REPORT.md -> docs/project_docs/"
fi

if [ -f "PROJECT_STRUCTURE.md" ]; then
    mv PROJECT_STRUCTURE.md docs/project_docs/
    echo "移动: PROJECT_STRUCTURE.md -> docs/project_docs/"
fi

if [ -f "PROJECT_STRUCTURE_ANALYSIS.md" ]; then
    mv PROJECT_STRUCTURE_ANALYSIS.md docs/project_docs/
    echo "移动: PROJECT_STRUCTURE_ANALYSIS.md -> docs/project_docs/"
fi

if [ -f "README_ORIGINAL.md" ]; then
    mv README_ORIGINAL.md docs/project_docs/
    echo "移动: README_ORIGINAL.md -> docs/project_docs/"
fi

# 移动论文和技术文档到docs/papers/
if [ -f "ORCDF-KDD-2024.pdf" ]; then
    mv ORCDF-KDD-2024.pdf docs/papers/
    echo "移动: ORCDF-KDD-2024.pdf -> docs/papers/"
fi

if [ -f "ORCDF_Platform_Design_Implementation__2025-07-23T08-23-27.md" ]; then
    mv "ORCDF_Platform_Design_Implementation__2025-07-23T08-23-27.md" docs/papers/
    echo "移动: ORCDF_Platform_Design_Implementation -> docs/papers/"
fi

echo "🖼️ 移动图片文件..."

# 移动图片文件到docs/images/
if [ -f "combined_knowledge_dependency_matrix.png" ]; then
    mv combined_knowledge_dependency_matrix.png docs/images/
    echo "移动: combined_knowledge_dependency_matrix.png -> docs/images/"
fi

# 移动img目录到docs/images/
if [ -d "img" ]; then
    mv img/* docs/images/ 2>/dev/null || true
    rmdir img 2>/dev/null || true
    echo "移动: img/* -> docs/images/"
fi

echo "🔧 移动工具脚本..."

# 移动工具脚本到scripts/utilities/
if [ -f "check_database_accuracy.py" ]; then
    mv check_database_accuracy.py scripts/utilities/
    echo "移动: check_database_accuracy.py -> scripts/utilities/"
fi

if [ -f "check_db.py" ]; then
    mv check_db.py scripts/utilities/
    echo "移动: check_db.py -> scripts/utilities/"
fi

if [ -f "fix_accuracy_data.py" ]; then
    mv fix_accuracy_data.py scripts/utilities/
    echo "移动: fix_accuracy_data.py -> scripts/utilities/"
fi

if [ -f "strategy_analysis.py" ]; then
    mv strategy_analysis.py scripts/utilities/
    echo "移动: strategy_analysis.py -> scripts/utilities/"
fi

if [ -f "test_api.py" ]; then
    mv test_api.py scripts/utilities/
    echo "移动: test_api.py -> scripts/utilities/"
fi

if [ -f "run_orcdf_quick.py" ]; then
    mv run_orcdf_quick.py scripts/utilities/
    echo "移动: run_orcdf_quick.py -> scripts/utilities/"
fi

echo "📄 移动临时文件..."

# 移动临时文件到data/temp/
if [ -f "test_result.txt" ]; then
    mv test_result.txt data/temp/
    echo "移动: test_result.txt -> data/temp/"
fi

echo "🏗️ 处理剩余的目录..."

# 处理EduSim目录（应该已经移动到simulation/environments/，这里是重复的）
if [ -d "EduSim" ] && [ -d "simulation/environments/EduSim" ]; then
    echo "检测到重复的EduSim目录，删除根目录下的副本..."
    rm -rf EduSim
    echo "删除: 根目录下的EduSim/ (已存在于simulation/environments/)"
fi

echo "📋 创建简洁的根目录README..."

# 创建新的README.md
cat > README.md << 'EOF'
# EduBrain - 智能教育系统

## 🎯 项目简介

EduBrain是一个综合性的智能教育系统，集成了认知诊断、推荐系统、学习路径规划和教育仿真等多个模块。

## 🏗️ 项目结构

```
EduBrain/
├── 📊 data/                    # 数据模块
├── 🧠 cognitive_diagnosis/     # 认知诊断模块  
├── 🎲 recommendation/          # 推荐系统模块
├── 🛤️ path_planning/           # 学习路径规划模块
├── 🎮 simulation/              # 仿真环境模块
├── 🌐 web_platform/            # Web平台模块
├── 🔧 tools/                   # 工具模块
├── 📚 docs/                    # 文档
├── 📋 configs/                 # 配置文件
├── 🚀 scripts/                 # 脚本工具
└── 🧪 tests/                   # 测试代码
```

## 🚀 快速开始

### 1. 环境设置
```bash
# 激活ORCDF环境
conda activate orcdf

# 或创建新环境
conda env create -f environment.yml
```

### 2. 运行认知诊断
```bash
# 训练ORCDF模型
python exp_orcdf.py --method orcdf --data_type Assist0910 --epoch 3

# 或使用模块化版本
python cognitive_diagnosis/train_orcdf.py
```

### 3. 运行推荐系统
```bash
cd recommendation/afm_improved
python run.py
```

### 4. 分析结果
```bash
cd recommendation/afm_improved
python analyze_orcdf_results.py
python cognitive_afm_integration.py
```

## 📚 文档

- [项目结构说明](docs/project_docs/PROJECT_STRUCTURE.md)
- [执行计划](docs/project_docs/EXECUTION_PLAN.md)
- [下一步指南](docs/project_docs/NEXT_STEPS_GUIDE.md)
- [API文档](docs/api/)
- [教程](docs/tutorials/)

## 🔧 主要功能

- **认知诊断**: 使用ORCDF模型评估学生知识掌握度
- **智能推荐**: 基于AFM的个性化题目推荐
- **路径规划**: 基于认知状态的学习路径规划
- **教育仿真**: 学习过程仿真和效果评估

## 📊 数据集

支持多种教育数据集：
- Assist0910
- Assist17  
- Junyi
- NeurIPS2020

## 🤝 贡献

欢迎贡献代码和建议！请查看贡献指南。

## 📄 许可证

[许可证信息]

---

*更多详细信息请查看 docs/ 目录下的文档*
EOF

echo "✅ 根目录清理完成！"
echo ""
echo "📋 清理总结："
echo "  ✅ 移动了项目文档到 docs/project_docs/"
echo "  ✅ 移动了论文到 docs/papers/"
echo "  ✅ 移动了图片到 docs/images/"
echo "  ✅ 移动了工具脚本到 scripts/utilities/"
echo "  ✅ 移动了临时文件到 data/temp/"
echo "  ✅ 删除了重复的目录"
echo "  ✅ 创建了新的README.md"
echo ""
echo "🎯 现在根目录应该只包含："
echo "  - 核心模块目录"
echo "  - 重要配置文件 (environment.yml, requirements.txt)"
echo "  - 主要脚本 (exp_orcdf.py)"
echo "  - README.md"
echo ""

# 显示清理后的根目录内容
echo "📁 清理后的根目录内容："
ls -la | grep -E '^d|^-' | grep -v '^total' | head -20
