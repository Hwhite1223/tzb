#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成AFM实验结果的简化可视化图表（基础版本）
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

# 专业科研配色方案（基于提供的配色图）
COLORS = {
    'primary': '#5F97D2',      # 蓝色 - 主要数据 (RGB: 95 151 210)
    'secondary': '#9394E7',    # 紫色 - 次要数据 (RGB: 147 148 231)
    'accent': '#F1D77E',       # 黄色 - 强调 (RGB: 241 215 126)
    'success': '#63E398',      # 绿色 - 成功/最佳 (RGB: 99 227 152)
    'neutral': '#934B43',      # 棕色 - 中性 (RGB: 147 75 67)
    'light': '#F2F2F2',        # 浅灰 - 背景
    'dark': '#404040',         # 深灰 - 文字
    'coral': '#D76364',        # 珊瑚色 (RGB: 215 99 100)
    'salmon': '#EF7A6D',       # 鲑鱼色 (RGB: 239 122 109)
    'lime': '#B1CF46',         # 青柠色 (RGB: 177 206 70)
    'light_blue': '#9DC3E7'    # 浅蓝色 (RGB: 157 195 231)
}

# 科研风格渐变色系
GRADIENT_COLORS = ['#9DC3E7', '#5F97D2', '#9394E7', '#63E398', '#F1D77E', '#EF7A6D']
PERFORMANCE_COLORS = ['#63E398', '#5F97D2', '#F1D77E']

def plot_method_comparison():
    """绘制不同方法的匹配度对比图"""
    methods = ['原始AFM', '暴力对齐', 'ID空间分离', '任务类型嵌入']
    matching_rates = [30.0, 45.0, 66.6, 74.1]
    colors = [COLORS['neutral'], COLORS['coral'], COLORS['primary'], COLORS['success']]

    fig, ax = plt.subplots(figsize=(12, 8))

    # 创建柔和的柱状图
    bars = ax.bar(methods, matching_rates, color=colors, alpha=0.8,
                  edgecolor=COLORS['dark'], linewidth=1.0)

    # 添加数值标签
    for i, (bar, rate) in enumerate(zip(bars, matching_rates)):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 1.5,
                f'{rate}%', ha='center', va='bottom', fontsize=13,
                fontweight='bold', color=COLORS['dark'])

        # 为最佳结果添加特殊标记
        if i == len(bars) - 1:  # 最后一个是最佳结果
            ax.text(bar.get_x() + bar.get_width()/2., height/2,
                    '★', ha='center', va='center', fontsize=20,
                    color='white', fontweight='bold')

    # 添加目标线（更柔和）
    ax.axhline(y=65, color=COLORS['accent'], linestyle='--', linewidth=2.0,
               alpha=0.7, label='初始目标 (65%)')
    ax.axhline(y=70, color=COLORS['success'], linestyle='--', linewidth=2.0,
               alpha=0.7, label='优秀目标 (70%)')

    ax.set_ylabel('Top-20匹配度 (%)', fontsize=14, fontweight='600')
    ax.set_title('AFM与ORCDF对齐方法效果对比', fontsize=16, fontweight='bold',
                 pad=25, color=COLORS['dark'])
    ax.set_ylim(0, 82)

    # 美化网格
    ax.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax.set_axisbelow(True)

    # 美化图例
    legend = ax.legend(fontsize=12, frameon=True, fancybox=True, shadow=True)
    legend.get_frame().set_facecolor('white')
    legend.get_frame().set_alpha(0.9)

    # 设置坐标轴样式
    ax.tick_params(axis='both', which='major', labelsize=11, colors=COLORS['dark'])
    plt.xticks(rotation=0)  # 不旋转，更清晰

    plt.tight_layout()
    plt.savefig('method_comparison.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.show()

def plot_weight_search():
    """绘制权重搜索结果"""
    weights = np.array([1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2, 2.5])
    matching_rates = np.array([74.0, 74.1, 69.9, 70.3, 72.2, 68.9, 68.4, 71.2, 73.6, 70.8, 71.9])
    aucs = np.array([0.6756, 0.6733, 0.6795, 0.6758, 0.6738, 0.6779, 0.6802, 0.6758, 0.6753, 0.6813, 0.6827])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 11))

    # 匹配度图 - 使用浅色配色
    colors = [COLORS['success'] if rate >= 74.0 else COLORS['primary'] if rate >= 70.0 else COLORS['accent'] for rate in matching_rates]
    bars1 = ax1.bar(weights, matching_rates, color=colors, alpha=0.75,
                    edgecolor=COLORS['dark'], linewidth=1.0, width=0.08)

    # 标记最佳点
    best_idx = np.argmax(matching_rates)
    ax1.annotate(f'最佳: {matching_rates[best_idx]}%',
                xy=(weights[best_idx], matching_rates[best_idx]),
                xytext=(weights[best_idx]+0.4, matching_rates[best_idx]+2.5),
                arrowprops=dict(arrowstyle='->', color=COLORS['success'], lw=2.5),
                fontsize=12, fontweight='bold', color=COLORS['success'],
                bbox=dict(boxstyle="round,pad=0.3", facecolor='white',
                         edgecolor=COLORS['success'], alpha=0.9))

    # 添加数值标签
    for i, (weight, rate) in enumerate(zip(weights, matching_rates)):
        if rate >= 74.0:  # 只为最佳结果添加标签
            ax1.text(weight, rate + 0.8, f'{rate}%', ha='center', va='bottom',
                    fontsize=10, fontweight='bold', color=COLORS['success'])

    ax1.set_ylabel('Top-20匹配度 (%)', fontsize=13, fontweight='600')
    ax1.set_title('权重搜索结果 - 匹配度', fontsize=15, fontweight='bold',
                  pad=20, color=COLORS['dark'])
    ax1.axhline(y=70, color=COLORS['accent'], linestyle='--', linewidth=2,
                alpha=0.8, label='优秀线 (70%)')
    ax1.set_ylim(65, 76)

    # 美化图例和网格
    legend1 = ax1.legend(fontsize=11, frameon=True, fancybox=True, shadow=True)
    legend1.get_frame().set_facecolor('white')
    ax1.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax1.set_axisbelow(True)

    # AUC图 - 柔和风格
    line = ax2.plot(weights, aucs, 'o-', color=COLORS['primary'], linewidth=2.5,
                   markersize=7, alpha=0.8, markerfacecolor=COLORS['primary'],
                   markeredgecolor='white', markeredgewidth=1.5)
    ax2.fill_between(weights, aucs, alpha=0.2, color=COLORS['primary'])

    # 添加AUC数值标签（仅显示最高和最低）
    max_auc_idx = np.argmax(aucs)
    min_auc_idx = np.argmin(aucs)
    ax2.annotate(f'{aucs[max_auc_idx]:.4f}',
                xy=(weights[max_auc_idx], aucs[max_auc_idx]),
                xytext=(weights[max_auc_idx], aucs[max_auc_idx] + 0.003),
                ha='center', va='bottom', fontsize=10, fontweight='bold',
                color=COLORS['primary'])

    ax2.set_xlabel('掌握度权重', fontsize=13, fontweight='600')
    ax2.set_ylabel('AUC', fontsize=13, fontweight='600')
    ax2.set_title('权重搜索结果 - 模型性能', fontsize=15, fontweight='bold',
                  pad=20, color=COLORS['dark'])
    ax2.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax2.set_axisbelow(True)

    # 设置坐标轴样式
    for ax in [ax1, ax2]:
        ax.tick_params(axis='both', which='major', labelsize=11, colors=COLORS['dark'])
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig('weight_search_results.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.show()

def plot_performance_comparison():
    """绘制性能对比柱状图"""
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

    # 添加数值标签 - 增大字体
    all_bars = [bars1, bars2, bars3]
    all_values = [matching_rates, np.array(aucs)*100, np.array(accs)*100]

    for bars, values in zip(all_bars, all_values):
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1.5,
                    f'{value:.1f}', ha='center', va='bottom', fontsize=14,
                    fontweight='bold', color=COLORS['dark'])

    # 添加改进箭头和百分比 - 增大字体
    improvement_matching = (matching_rates[1] - matching_rates[0]) / matching_rates[0] * 100
    ax.annotate(f'+{improvement_matching:.0f}%',
                xy=(0.5, 52), ha='center', va='center',
                fontsize=15, fontweight='bold', color=COLORS['success'],
                bbox=dict(boxstyle="round,pad=0.3", facecolor='white',
                         edgecolor=COLORS['success'], alpha=0.9))

    # 增大坐标轴标签字体
    ax.set_ylabel('分数', fontsize=16, fontweight='600')
    ax.set_title('性能对比：原始AFM vs 任务类型嵌入AFM', fontsize=18, fontweight='bold',
                 pad=25, color=COLORS['dark'])
    ax.set_xticks(x)
    ax.set_xticklabels(methods, fontsize=14)
    ax.set_ylim(0, 85)

    # 美化图例 - 增大字体
    legend = ax.legend(fontsize=14, frameon=True, fancybox=True, shadow=True,
                      loc='upper left')
    legend.get_frame().set_facecolor('white')
    legend.get_frame().set_alpha(0.9)

    # 美化网格和坐标轴 - 增大刻度字体
    ax.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis='both', which='major', labelsize=13, colors=COLORS['dark'])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig('performance_comparison.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()  # 关闭图表，不显示

def create_results_summary():
    """创建结果摘要图"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

    # 添加子图标注
    ax1.text(-0.1, 1.05, '(a)', transform=ax1.transAxes, fontsize=16, fontweight='bold',
             va='bottom', ha='right')
    ax2.text(-0.1, 1.05, '(b)', transform=ax2.transAxes, fontsize=16, fontweight='bold',
             va='bottom', ha='right')
    ax3.text(-0.1, 1.05, '(c)', transform=ax3.transAxes, fontsize=16, fontweight='bold',
             va='bottom', ha='right')
    ax4.text(-0.1, 1.05, '(d)', transform=ax4.transAxes, fontsize=16, fontweight='bold',
             va='bottom', ha='right')

    # 1. 最佳结果展示 - 去掉权重，只显示性能指标
    metrics = ['匹配度\n(%)', 'AUC\n(×100)', 'ACC\n(×100)']
    values = [74.1, 67.33, 76.44]
    colors = [COLORS['success'], COLORS['primary'], COLORS['accent']]

    bars = ax1.bar(metrics, values, color=colors, alpha=0.75,
                   edgecolor=COLORS['dark'], linewidth=1.0)
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 1.5,
                f'{value}', ha='center', va='bottom', fontsize=12,
                fontweight='bold', color=COLORS['dark'])

    # 在图表上方添加权重信息
    ax1.text(0.5, 0.95, '最优权重: 1.1', transform=ax1.transAxes,
             ha='center', va='top', fontsize=11, fontweight='bold',
             bbox=dict(boxstyle="round,pad=0.3", facecolor=COLORS['light'],
                      edgecolor=COLORS['secondary'], alpha=0.8))

    ax1.set_title('最佳结果', fontsize=14, fontweight='bold',
                  pad=15, color=COLORS['dark'])
    ax1.set_ylabel('数值', fontsize=12, fontweight='600')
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

    ax2.set_xlabel('权重', fontsize=12, fontweight='600')
    ax2.set_ylabel('匹配度 (%)', fontsize=12, fontweight='600')
    ax2.set_title('权重 vs 匹配度', fontsize=14, fontweight='bold',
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
    ax3.set_title('评级分布', fontsize=14, fontweight='bold',
                  pad=15, color=COLORS['dark'])

    # 美化饼图文字
    for text in texts:
        text.set_fontsize(12)
        text.set_fontweight('600')
        text.set_color(COLORS['dark'])
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(11)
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
                fontsize=11, fontweight='bold', color=COLORS['dark'])

    ax4.set_ylabel('匹配度 (%)', fontsize=12, fontweight='600')
    ax4.set_title('改进历程', fontsize=14, fontweight='bold',
                  pad=15, color=COLORS['dark'])
    ax4.grid(True, alpha=0.4, linestyle='-', linewidth=0.8)
    ax4.set_axisbelow(True)
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)
    plt.setp(ax4.xaxis.get_majorticklabels(), rotation=30)
    
    # 统一设置所有子图的坐标轴样式
    for ax in [ax1, ax2, ax3, ax4]:
        if ax != ax3:  # 饼图不需要设置坐标轴
            ax.tick_params(axis='both', which='major', labelsize=10, colors=COLORS['dark'])

    plt.tight_layout(pad=3.0)
    plt.savefig('results_summary.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.show()

if __name__ == "__main__":
    print("生成AFM实验可视化图表...")

    # 生成所有图表
    plot_method_comparison()
    plot_weight_search()
    plot_performance_comparison()
    create_results_summary()

    print("所有图表生成成功！")
    print("生成的文件:")
    print("- method_comparison.png: 方法对比图")
    print("- weight_search_results.png: 权重搜索结果")
    print("- performance_comparison.png: 性能对比图")
    print("- results_summary.png: 结果摘要仪表板")
