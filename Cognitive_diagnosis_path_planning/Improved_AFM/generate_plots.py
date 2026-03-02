#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成AFM实验结果的可视化图表
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.patches import Rectangle
import matplotlib.patches as mpatches

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def plot_method_comparison():
    """绘制不同方法的匹配度对比图"""
    methods = ['原始AFM', '暴力对齐', 'ID空间分离', '任务类型嵌入']
    matching_rates = [30.0, 45.0, 66.6, 74.1]
    colors = ['#ff6b6b', '#ffa502', '#3742fa', '#2ed573']
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    bars = ax.bar(methods, matching_rates, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # 添加数值标签
    for i, (bar, rate) in enumerate(zip(bars, matching_rates)):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{rate}%', ha='center', va='bottom', fontsize=14, fontweight='bold')
        
        # 添加改进幅度
        if i > 0:
            improvement = rate - matching_rates[i-1]
            ax.annotate(f'+{improvement:.1f}%', 
                       xy=(bar.get_x() + bar.get_width()/2., height/2),
                       ha='center', va='center', fontsize=12, 
                       bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
    
    # 添加目标线
    ax.axhline(y=65, color='red', linestyle='--', linewidth=2, alpha=0.7, label='初始目标 (65%)')
    ax.axhline(y=70, color='orange', linestyle='--', linewidth=2, alpha=0.7, label='优秀目标 (70%)')
    
    ax.set_ylabel('Top-20匹配度 (%)', fontsize=14)
    ax.set_title('AFM与ORCDF对齐方法效果对比', fontsize=16, fontweight='bold', pad=20)
    ax.set_ylim(0, 80)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=12)
    
    plt.tight_layout()
    plt.savefig('method_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_weight_search_results():
    """绘制权重搜索结果"""
    weights = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2, 2.5]
    matching_rates = [74.0, 74.1, 69.9, 70.3, 72.2, 68.9, 68.4, 71.2, 73.6, 70.8, 71.9]
    aucs = [0.6756, 0.6733, 0.6795, 0.6758, 0.6738, 0.6779, 0.6802, 0.6758, 0.6753, 0.6813, 0.6827]
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # 匹配度图
    colors = ['#2ed573' if rate >= 74.0 else '#3742fa' if rate >= 70.0 else '#ffa502' for rate in matching_rates]
    bars1 = ax1.bar(weights, matching_rates, color=colors, alpha=0.8, edgecolor='black')
    
    # 标记最佳点
    best_idx = np.argmax(matching_rates)
    ax1.annotate(f'最佳: {matching_rates[best_idx]}%', 
                xy=(weights[best_idx], matching_rates[best_idx]),
                xytext=(weights[best_idx]+0.3, matching_rates[best_idx]+2),
                arrowprops=dict(arrowstyle='->', color='red', lw=2),
                fontsize=12, fontweight='bold', color='red')
    
    ax1.set_ylabel('Top-20匹配度 (%)', fontsize=12)
    ax1.set_title('权重搜索结果 - 匹配度', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=70, color='orange', linestyle='--', alpha=0.7, label='优秀线 (70%)')
    ax1.legend()
    
    # AUC图
    line = ax2.plot(weights, aucs, 'o-', color='#e74c3c', linewidth=2, markersize=8, alpha=0.8)
    ax2.fill_between(weights, aucs, alpha=0.3, color='#e74c3c')
    
    ax2.set_xlabel('掌握度权重', fontsize=12)
    ax2.set_ylabel('AUC', fontsize=12)
    ax2.set_title('权重搜索结果 - 模型性能', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('weight_search_results.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_performance_radar():
    """绘制性能雷达图"""
    from math import pi
    
    categories = ['匹配度', 'AUC', 'ACC', '稳定性', '简洁性']
    
    # 归一化分数 (0-1)
    original_afm = [0.3, 0.65, 0.75, 0.8, 1.0]  # 原始AFM
    task_embedding = [0.741, 0.673, 0.764, 0.9, 0.9]  # 任务类型嵌入
    
    N = len(categories)
    angles = [n / float(N) * 2 * pi for n in range(N)]
    angles += angles[:1]
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    # 原始AFM
    original_afm += original_afm[:1]
    ax.plot(angles, original_afm, 'o-', linewidth=2, label='原始AFM', color='#ff6b6b')
    ax.fill(angles, original_afm, alpha=0.25, color='#ff6b6b')
    
    # 任务类型嵌入AFM
    task_embedding += task_embedding[:1]
    ax.plot(angles, task_embedding, 'o-', linewidth=2, label='任务类型嵌入AFM', color='#2ed573')
    ax.fill(angles, task_embedding, alpha=0.25, color='#2ed573')
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=12)
    ax.set_ylim(0, 1)
    ax.set_title('AFM方法综合性能对比', size=16, fontweight='bold', pad=30)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0), fontsize=12)
    ax.grid(True)
    
    plt.tight_layout()
    plt.savefig('performance_radar.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_results_table():
    """创建实验结果表格"""
    data = {
        '权重': [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2, 2.5],
        '匹配度(%)': [74.0, 74.1, 69.9, 70.3, 72.2, 68.9, 68.4, 71.2, 73.6, 70.8, 71.9],
        'AUC': [0.6756, 0.6733, 0.6795, 0.6758, 0.6738, 0.6779, 0.6802, 0.6758, 0.6753, 0.6813, 0.6827],
        'ACC': [0.7679, 0.7644, 0.7599, 0.7489, 0.7234, 0.7527, 0.7511, 0.7523, 0.7659, 0.7699, 0.7682],
        '评级': ['EXCELLENT', 'EXCELLENT', 'GOOD', 'EXCELLENT', 'EXCELLENT', 
                'GOOD', 'GOOD', 'EXCELLENT', 'EXCELLENT', 'EXCELLENT', 'EXCELLENT']
    }
    
    df = pd.DataFrame(data)
    
    # 创建表格可视化
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.axis('tight')
    ax.axis('off')
    
    # 创建表格
    table = ax.table(cellText=df.values, colLabels=df.columns, 
                    cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
    
    # 设置表格样式
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2)
    
    # 高亮最佳结果
    for i in range(len(df)):
        if df.iloc[i]['匹配度(%)'] >= 74.0:
            for j in range(len(df.columns)):
                table[(i+1, j)].set_facecolor('#2ed573')
                table[(i+1, j)].set_text_props(weight='bold', color='white')
        elif df.iloc[i]['匹配度(%)'] >= 70.0:
            for j in range(len(df.columns)):
                table[(i+1, j)].set_facecolor('#3742fa')
                table[(i+1, j)].set_text_props(color='white')
    
    # 设置表头样式
    for j in range(len(df.columns)):
        table[(0, j)].set_facecolor('#34495e')
        table[(0, j)].set_text_props(weight='bold', color='white')
    
    plt.title('任务类型嵌入AFM权重搜索详细结果', fontsize=16, fontweight='bold', pad=20)
    plt.savefig('results_table.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return df

def plot_architecture_comparison():
    """绘制架构对比图"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # 传统AFM架构
    ax1.text(0.5, 0.9, '传统AFM', ha='center', va='center', fontsize=14, fontweight='bold',
             bbox=dict(boxstyle="round,pad=0.5", facecolor='#ff6b6b', alpha=0.8))
    
    components1 = ['用户嵌入', '题目嵌入', '知识点嵌入', 'AFM层', '输出层']
    y_positions1 = [0.75, 0.6, 0.45, 0.3, 0.15]
    
    for comp, y in zip(components1, y_positions1):
        ax1.text(0.5, y, comp, ha='center', va='center', fontsize=12,
                bbox=dict(boxstyle="round,pad=0.3", facecolor='lightblue', alpha=0.7))
        if y > 0.15:
            ax1.arrow(0.5, y-0.05, 0, -0.05, head_width=0.02, head_length=0.02, fc='black', ec='black')
    
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    ax1.set_title('传统AFM架构', fontsize=14, fontweight='bold')
    ax1.axis('off')
    
    # 任务类型嵌入AFM架构
    ax2.text(0.5, 0.9, '任务类型嵌入AFM', ha='center', va='center', fontsize=14, fontweight='bold',
             bbox=dict(boxstyle="round,pad=0.5", facecolor='#2ed573', alpha=0.8))
    
    components2 = ['用户嵌入', '题目嵌入', '知识点嵌入', '任务类型嵌入', 'AFM层', '输出层']
    y_positions2 = [0.75, 0.6, 0.45, 0.35, 0.2, 0.05]
    colors2 = ['lightblue', 'lightblue', 'lightblue', '#2ed573', 'lightblue', 'lightblue']
    
    for comp, y, color in zip(components2, y_positions2, colors2):
        alpha = 1.0 if color == '#2ed573' else 0.7
        weight = 'bold' if color == '#2ed573' else 'normal'
        ax2.text(0.5, y, comp, ha='center', va='center', fontsize=12, fontweight=weight,
                bbox=dict(boxstyle="round,pad=0.3", facecolor=color, alpha=alpha))
        if y > 0.05:
            ax2.arrow(0.5, y-0.03, 0, -0.05, head_width=0.02, head_length=0.02, fc='black', ec='black')
    
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.set_title('任务类型嵌入AFM架构', fontsize=14, fontweight='bold')
    ax2.axis('off')
    
    plt.tight_layout()
    plt.savefig('architecture_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    print("生成AFM实验结果可视化图表...")
    
    # 生成所有图表
    plot_method_comparison()
    plot_weight_search_results()
    plot_performance_radar()
    create_results_table()
    plot_architecture_comparison()
    
    print("所有图表已生成完成！")
    print("生成的文件:")
    print("- method_comparison.png: 方法对比图")
    print("- weight_search_results.png: 权重搜索结果")
    print("- performance_radar.png: 性能雷达图")
    print("- results_table.png: 详细结果表格")
    print("- architecture_comparison.png: 架构对比图")
