#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成带有子图标注的AFM实验结果摘要图
"""

import matplotlib.pyplot as plt
import numpy as np

# 设置专业科研论文风格
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 11
plt.rcParams['figure.figsize'] = (10, 6)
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

def create_results_summary():
    """创建带有子图标注的结果摘要图"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

    # 添加子图标注 (a), (b), (c), (d) - 放在每个子图下方居中
    ax1.text(0.5, -0.12, '(a)', transform=ax1.transAxes, fontsize=18, fontweight='bold',
             va='top', ha='center', color=COLORS['dark'])
    ax2.text(0.5, -0.12, '(b)', transform=ax2.transAxes, fontsize=18, fontweight='bold',
             va='top', ha='center', color=COLORS['dark'])
    ax3.text(0.5, -0.12, '(c)', transform=ax3.transAxes, fontsize=18, fontweight='bold',
             va='top', ha='center', color=COLORS['dark'])
    ax4.text(0.5, -0.12, '(d)', transform=ax4.transAxes, fontsize=18, fontweight='bold',
             va='top', ha='center', color=COLORS['dark'])

    # 1. 最佳结果展示
    metrics = ['匹配度\n(%)', 'AUC\n(×100)', 'ACC\n(×100)']
    values = [74.1, 67.33, 76.44]
    colors = [COLORS['success'], COLORS['primary'], COLORS['accent']]

    bars = ax1.bar(metrics, values, color=colors, alpha=0.75,
                   edgecolor=COLORS['dark'], linewidth=1.0)
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 1.5,
                f'{value}', ha='center', va='bottom', fontsize=14,
                fontweight='bold', color=COLORS['dark'])

    # 在图表上方添加权重信息
    ax1.text(0.5, 0.95, '最优权重: 1.1', transform=ax1.transAxes,
             ha='center', va='top', fontsize=12, fontweight='bold',
             bbox=dict(boxstyle="round,pad=0.3", facecolor=COLORS['light'],
                      edgecolor=COLORS['secondary'], alpha=0.8))

    ax1.set_title('最佳结果', fontsize=16, fontweight='bold',
                  pad=15, color=COLORS['dark'])
    ax1.set_ylabel('数值', fontsize=14, fontweight='600')
    ax1.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax1.set_axisbelow(True)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    
    # 2. 权重分布 - 专业散点图
    weights = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2, 2.5]
    matching_rates = [74.0, 74.1, 69.9, 70.3, 72.2, 68.9, 68.4, 71.2, 73.6, 70.8, 71.9]

    # 根据匹配度设置颜色
    colors_scatter = [COLORS['success'] if rate >= 74.0 else COLORS['primary'] if rate >= 70.0 else COLORS['accent'] for rate in matching_rates]
    sizes = [120 if rate >= 74.0 else 80 for rate in matching_rates]

    scatter = ax2.scatter(weights, matching_rates, c=colors_scatter, s=sizes, alpha=0.7,
                         edgecolors=COLORS['dark'], linewidth=1.2)
    ax2.plot(weights, matching_rates, '--', alpha=0.6, color=COLORS['neutral'], linewidth=2)
    ax2.axhline(y=70, color=COLORS['accent'], linestyle='--', alpha=0.8, linewidth=2)

    ax2.set_xlabel('权重', fontsize=14, fontweight='600')
    ax2.set_ylabel('匹配度 (%)', fontsize=14, fontweight='600')
    ax2.set_title('权重 vs 匹配度', fontsize=16, fontweight='bold',
                  pad=15, color=COLORS['dark'])
    ax2.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax2.set_axisbelow(True)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    # 3. 评级分布 - 专业饼图
    ratings = ['优秀', '良好']
    counts = [8, 3]
    colors_pie = [COLORS['success'], COLORS['accent']]

    wedges, texts, autotexts = ax3.pie(counts, labels=ratings, colors=colors_pie,
                                      autopct='%1.0f%%', startangle=90,
                                      wedgeprops=dict(width=0.8, edgecolor=COLORS['dark'], linewidth=1.0))
    ax3.set_title('评级分布', fontsize=16, fontweight='bold',
                  pad=15, color=COLORS['dark'])

    # 美化饼图文字
    for text in texts:
        text.set_fontsize(14)
        text.set_fontweight('600')
        text.set_color(COLORS['dark'])
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(13)
        autotext.set_fontweight('bold')

    # 4. 改进历程 - 专业折线图
    stages = ['原始AFM', '暴力对齐', 'ID分离', '任务嵌入']
    improvements = [30, 45, 66.6, 74.1]

    ax4.plot(stages, improvements, 'o-', linewidth=3, markersize=10,
             color=COLORS['success'], markerfacecolor=COLORS['success'],
             markeredgecolor='white', markeredgewidth=1.5)
    ax4.fill_between(stages, improvements, alpha=0.2, color=COLORS['success'])

    for i, (stage, imp) in enumerate(zip(stages, improvements)):
        ax4.text(i, imp + 2.5, f'{imp}%', ha='center', va='bottom',
                fontsize=13, fontweight='bold', color=COLORS['dark'])

    ax4.set_ylabel('匹配度 (%)', fontsize=14, fontweight='600')
    ax4.set_title('改进历程', fontsize=16, fontweight='bold',
                  pad=15, color=COLORS['dark'])
    ax4.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax4.set_axisbelow(True)
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)
    plt.setp(ax4.xaxis.get_majorticklabels(), rotation=30)
    
    # 统一设置所有子图的坐标轴样式
    for ax in [ax1, ax2, ax3, ax4]:
        if ax != ax3:  # 饼图不需要设置坐标轴
            ax.tick_params(axis='both', which='major', labelsize=12, colors=COLORS['dark'])

    plt.tight_layout(pad=3.0)
    # 调整子图间距，为底部标注留出空间
    plt.subplots_adjust(bottom=0.15)
    plt.savefig('results_summary_with_labels.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    print("已生成带有子图标注的摘要图: results_summary_with_labels.png")
    plt.close()

if __name__ == "__main__":
    print("生成带有子图标注的AFM实验结果摘要图...")
    create_results_summary()
    print("完成!")
