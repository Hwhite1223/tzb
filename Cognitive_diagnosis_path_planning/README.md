# 认知诊断与路径规划

本项目包含认知诊断模型和改进的AFM模型实现。

## 项目结构

```
Cognitive_diagnosis_path_planning/
├── cognitive_diagnosis/          # 认知诊断模型
├── Improved_AFM/                # 改进的AFM模型
├── data/                        # 数据文件
│   └── datasets/
│       └── Assist0910/          # Assist0910数据集
├── tools/                       # 工具模块（包含CAT）
└── exp_orcdf.py                 # ORCDF实验主文件
```

## 快速开始

### 1. 环境要求

```bash
# 激活edubrain环境
conda activate edubrain

# 安装依赖包
pip install -r requirements.txt
```

或者手动安装主要依赖：
```bash
pip install torch==2.0.0 numpy==1.26.4 pandas==2.3.1 scikit-learn==1.7.1 dgl==2.1.0
```

### 2. 运行ORCDF认知诊断

使用以下命令运行ORCDF模型：

```bash
python exp_orcdf.py --method=orcdf --if_type=kscd --data_type=Assist0910 --ssl_temp=0.5 --ssl_weight=1e-3 --flip_ratio=0.15 --test_size=0.2 --seed=0 --batch_size=2048 --device=cuda:0 --gcn_layers=3 --epoch=3 --keep_prob=1.0 --lr=4e-3 --weight_decay=0
```

#### 参数说明：
- `--method=orcdf`: 使用ORCDF方法
- `--if_type=kscd`: 知识状态认知诊断类型
- `--data_type=Assist0910`: 使用Assist0910数据集
- `--ssl_temp=0.5`: 自监督学习温度参数
- `--ssl_weight=1e-3`: 自监督学习权重
- `--flip_ratio=0.15`: 数据翻转比例
- `--test_size=0.2`: 测试集比例
- `--seed=0`: 随机种子
- `--batch_size=2048`: 批次大小
- `--device=cuda:0`: 使用GPU设备
- `--gcn_layers=3`: GCN层数
- `--epoch=3`: 训练轮数
- `--keep_prob=1.0`: 保持概率
- `--lr=4e-3`: 学习率
- `--weight_decay=0`: 权重衰减

### 3. 运行改进的AFM模型

进入Improved_AFM文件夹查看详细说明：

```bash
cd "Improved_AFM"
python mastery_aware_afm.py
```

## 输出结果

- ORCDF模型会生成认知诊断结果文件
- AFM模型会生成掌握度预测和对齐结果

## 注意事项

1. 确保已复制data和tools目录到当前文件夹
2. 首次运行可能需要较长时间进行模型训练
3. 建议使用GPU加速训练过程
4. 结果文件会保存在各自的results目录中

## 问题排查

如果遇到问题，请检查：
1. 必要的依赖包是否已安装（torch, numpy, pandas等）
2. data/datasets/Assist0910/目录是否存在且包含数据文件
3. tools/CAT/目录是否存在

更多详细信息请查看各子目录的README文件。
