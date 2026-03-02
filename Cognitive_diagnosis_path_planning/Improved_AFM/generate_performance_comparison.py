#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成性能对比图（字体更大版本）
"""

import matplotlib.pyplot as plt
import numpy as np

# 设置专业科研论文风格
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 13  # 增大基础字体
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['axes.linewidth'] = 1.2
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3
plt.rcParams['grid.linewidth'] = 0.8

# 专业科研配色方案
COLORS = {
    'primary': '#5F97D2',      # 蓝色 - 主要数据
    'secondary': '#9394E7',    # 紫色 - 次要数据
    'accent': '#F1D77E',       # 黄色 - 强调
    'success': '#63E398',      # 绿色 - 成功/最佳
    'neutral': '#934B43',      # 棕色 - 中性
    'light': '#F2F2F2',        # 浅灰 - 背景
    'dark': '#404040',         # 深灰 - 文字
    'coral': '#D76364',        # 珊瑚色
    'salmon': '#EF7A6D',       # 鲑鱼色
    'lime': '#B1CF46',         # 青柠色
    'light_blue': '#9DC3E7'    # 浅蓝色
}

def plot_performance_comparison():
    """绘制性能对比柱状图（大字体版本）"""
    methods = ['原始AFM', '任务类型嵌入AFM']
    matching_rates = [30.0, 74.1]
    aucs = [0.65, 0.673]
    accs = [0.75, 0.764]

    x = np.arange(len(methods))
    width = 0.22

    fig, ax = plt.subplots(figsize=(12, 8))

    # 使用浅色配色
    bars1 = ax.bar(x - width, matching_rates, width, label='匹配度 (%)',
                   color=COLORS['success'], alpha=0.75, edgecolor=COLORS['dark'], linewidth=1.0)
    bars2 = ax.bar(x, np.array(aucs)*100, width, label='AUC (×100)',
                   color=COLORS['primary'], alpha=0.75, edgecolor=COLORS['dark'], linewidth=1.0)
    bars3 = ax.bar(x + width, np.array(accs)*100, width, label='ACC (×100)',
                   color=COLORS['accent'], alpha=0.75, edgecolor=COLORS['dark'], linewidth=1.0)

    # 添加数值标签 - 大字体
    all_bars = [bars1, bars2, bars3]
    all_values = [matching_rates, np.array(aucs)*100, np.array(accs)*100]

    for bars, values in zip(all_bars, all_values):
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1.5,
                    f'{value:.1f}', ha='center', va='bottom', fontsize=16,
                    fontweight='bold', color=COLORS['dark'])

    # 添加改进箭头和百分比 - 大字体
    improvement_matching = (matching_rates[1] - matching_rates[0]) / matching_rates[0] * 100
    ax.annotate(f'+{improvement_matching:.0f}%',
                xy=(0.5, 52), ha='center', va='center',
                fontsize=18, fontweight='bold', color=COLORS['success'],
                bbox=dict(boxstyle="round,pad=0.4", facecolor='white',
                         edgecolor=COLORS['success'], alpha=0.9))

    # 大字体坐标轴标签
    ax.set_ylabel('分数', fontsize=18, fontweight='600')
    ax.set_title('性能对比：原始AFM vs 任务类型嵌入AFM', fontsize=20, fontweight='bold',
                 pad=25, color=COLORS['dark'])
    ax.set_xticks(x)
    ax.set_xticklabels(methods, fontsize=16)
    ax.set_ylim(0, 85)

    # 美化图例 - 大字体
    legend = ax.legend(fontsize=16, frameon=True, fancybox=True, shadow=True,
                      loc='upper left')
    legend.get_frame().set_facecolor('white')
    legend.get_frame().set_alpha(0.9)

    # 美化网格和坐标轴 - 大字体刻度
    ax.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis='both', which='major', labelsize=15, colors=COLORS['dark'])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig('performance_comparison_large_font.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    print("已生成大字体性能对比图: performance_comparison_large_font.png")
    plt.close()

if __name__ == "__main__":
    print("生成大字体性能对比图...")
    plot_performance_comparison()
    print("完成!")
