#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速运行ORCDF认知诊断脚本
使用较小的参数快速获得认知诊断结果
"""

import torch
import numpy as np
import pickle
import json
import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent))

def set_seeds(seed: int):
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)

def run_orcdf_quick():
    """快速运行ORCDF"""
    try:
        from inscd.datahub import DataHub
        from inscd.models.static.graph import ORCDF
        
        print("开始快速ORCDF认知诊断...")
        
        # 设置参数
        config = {
            'data_type': 'Assist0910',
            'test_size': 0.2,
            'epoch': 1,  # 减少epoch数
            'seed': 42,
            'device': 'cuda',
            'gcn_layers': 2,  # 减少层数
            'latent_dim': 16,  # 减少维度
            'batch_size': 512,  # 增加batch size
            'lr': 1e-3,  # 增加学习率
            'if_type': 'ncd',
            'keep_prob': 0.9,
            'weight_decay': 0.001,
            'ssl_temp': 0.8,
            'ssl_weight': 1e-3,
            'flip_ratio': 0.1,
            'mode': 'all'
        }
        
        print(f"配置: {config}")
        
        # 设置随机种子
        set_seeds(config['seed'])
        
        # 加载数据
        print("加载数据...")
        datahub = DataHub(f"datasets/{config['data_type']}")
        datahub.random_split(source="total", to=["train", "test"], seed=config['seed'],
                           slice_out=1 - config['test_size'])
        
        print(f"数据统计:")
        print(f"  学生数: {datahub.student_num}")
        print(f"  题目数: {datahub.exercise_num}")
        print(f"  知识点数: {datahub.knowledge_num}")
        print(f"  响应记录数: {len(datahub)}")
        
        # 创建ORCDF模型
        print("创建ORCDF模型...")
        orcdf = ORCDF(datahub.student_num, datahub.exercise_num, datahub.knowledge_num)
        orcdf.build(
            latent_dim=config['latent_dim'],
            device=config['device'],
            if_type=config['if_type'],
            gcn_layers=config['gcn_layers'],
            keep_prob=config['keep_prob'],
            dtype=torch.float64,
            ssl_weight=config['ssl_weight'],
            ssl_temp=config['ssl_temp'],
            flip_ratio=config['flip_ratio'],
            mode=config['mode']
        )
        
        # 训练模型
        print("开始训练...")
        validate_metrics = ['auc', 'acc', 'ap', 'rmse', 'f1', 'doa', 'mad']
        orcdf.train(
            datahub, "train", "test", 
            valid_metrics=validate_metrics,
            batch_size=config['batch_size'], 
            epoch=config['epoch'], 
            lr=config['lr'],
            weight_decay=config['weight_decay']
        )
        
        # 获取认知诊断结果
        print("获取认知诊断结果...")
        diagnosis_results = orcdf.diagnose()
        
        print("示例诊断结果 (学生0):")
        print(diagnosis_results[0])
        
        # 转换为numpy数组
        if torch.is_tensor(diagnosis_results):
            diagnosis_numpy = diagnosis_results.detach().cpu().numpy()
        else:
            diagnosis_numpy = np.array(diagnosis_results)
        
        # 保存结果
        diagnosis_file = f"orcdf_diagnosis_{config['data_type']}_seed{config['seed']}_quick.pkl"
        save_data = {
            'diagnosis_results': diagnosis_numpy,
            'config': config,
            'student_num': datahub.student_num,
            'knowledge_num': datahub.knowledge_num,
            'exercise_num': datahub.exercise_num,
            'q_matrix': datahub.q_matrix.tolist() if hasattr(datahub, 'q_matrix') else None
        }
        
        with open(diagnosis_file, 'wb') as f:
            pickle.dump(save_data, f)
        
        print(f"认知诊断结果已保存到: {diagnosis_file}")
        print(f"诊断结果形状: {diagnosis_numpy.shape}")
        print(f"学生数量: {datahub.student_num}")
        print(f"知识点数量: {datahub.knowledge_num}")
        
        # 保存为JSON格式（部分数据）
        json_file = f"orcdf_diagnosis_{config['data_type']}_seed{config['seed']}_quick.json"
        json_data = {
            'config': config,
            'student_num': int(datahub.student_num),
            'knowledge_num': int(datahub.knowledge_num),
            'exercise_num': int(datahub.exercise_num),
            'diagnosis_shape': list(diagnosis_numpy.shape),
            'sample_diagnosis': {
                f'student_{i}': diagnosis_numpy[i].tolist() 
                for i in range(min(5, len(diagnosis_numpy)))
            },
            'diagnosis_statistics': {
                'mean': float(np.mean(diagnosis_numpy)),
                'std': float(np.std(diagnosis_numpy)),
                'min': float(np.min(diagnosis_numpy)),
                'max': float(np.max(diagnosis_numpy))
            }
        }
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        print(f"诊断结果摘要已保存到: {json_file}")
        
        return diagnosis_file, json_file
        
    except Exception as e:
        print(f"ORCDF运行失败: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def analyze_diagnosis_results(diagnosis_file):
    """分析诊断结果"""
    try:
        with open(diagnosis_file, 'rb') as f:
            data = pickle.load(f)
        
        diagnosis_results = data['diagnosis_results']
        config = data['config']
        
        print(f"\n=== 诊断结果分析 ===")
        print(f"数据集: {config['data_type']}")
        print(f"学生数量: {data['student_num']}")
        print(f"知识点数量: {data['knowledge_num']}")
        print(f"诊断结果形状: {diagnosis_results.shape}")
        
        # 统计分析
        print(f"\n=== 统计信息 ===")
        print(f"平均掌握度: {np.mean(diagnosis_results):.3f}")
        print(f"标准差: {np.std(diagnosis_results):.3f}")
        print(f"最小值: {np.min(diagnosis_results):.3f}")
        print(f"最大值: {np.max(diagnosis_results):.3f}")
        
        # 分析每个学生的薄弱知识点
        print(f"\n=== 薄弱知识点分析 (前5个学生) ===")
        for i in range(min(5, len(diagnosis_results))):
            student_mastery = diagnosis_results[i]
            weak_kcs = np.argsort(student_mastery)[:3]  # 最薄弱的3个知识点
            print(f"学生{i}: 薄弱知识点 {weak_kcs.tolist()}, 掌握度 {student_mastery[weak_kcs]}")
        
        return True
        
    except Exception as e:
        print(f"分析诊断结果失败: {e}")
        return False

def main():
    """主函数"""
    print("开始快速ORCDF认知诊断...")
    
    # 运行ORCDF
    diagnosis_file, json_file = run_orcdf_quick()
    
    if diagnosis_file:
        print(f"\n✓ ORCDF运行成功!")
        print(f"  诊断结果文件: {diagnosis_file}")
        print(f"  摘要文件: {json_file}")
        
        # 分析结果
        analyze_diagnosis_results(diagnosis_file)
        
        print(f"\n现在可以运行 AFM_szy/analyze_orcdf_results.py 来进行匹配度分析")
        
    else:
        print("✗ ORCDF运行失败")

if __name__ == "__main__":
    main()
