#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键运行所有可视化脚本
"""

import os
import sys

def check_dependencies():
    """检查依赖包"""
    required_packages = ['matplotlib', 'numpy']
    optional_packages = ['seaborn', 'pandas']
    
    missing_required = []
    missing_optional = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_required.append(package)
    
    for package in optional_packages:
        try:
            __import__(package)
        except ImportError:
            missing_optional.append(package)
    
    if missing_required:
        print(f"❌ 缺少必需的包: {', '.join(missing_required)}")
        print("请运行: pip install matplotlib numpy")
        return False
    
    if missing_optional:
        print(f"⚠️  缺少可选包: {', '.join(missing_optional)}")
        print("建议运行: pip install seaborn pandas")
        print("将使用简化版本生成图表")
        return "simple"
    
    print("✅ 所有依赖包都已安装")
    return True

def run_visualization():
    """运行可视化脚本"""
    print("="*60)
    print("AFM实验结果可视化生成器")
    print("="*60)
    
    # 检查依赖
    deps_status = check_dependencies()
    
    if deps_status == False:
        return
    
    # 选择运行的脚本
    if deps_status == True:
        print("\n选择要运行的可视化脚本:")
        print("1. 完整版 (包含所有图表)")
        print("2. 简化版 (基础图表)")
        print("3. 两个都运行")
        
        choice = input("请选择 (1/2/3): ").strip()
        
        if choice == "1":
            scripts = ["generate_plots.py"]
        elif choice == "2":
            scripts = ["generate_simple_plots.py"]
        elif choice == "3":
            scripts = ["generate_plots.py", "generate_simple_plots.py"]
        else:
            print("无效选择，使用简化版")
            scripts = ["generate_simple_plots.py"]
    else:
        scripts = ["generate_simple_plots.py"]
    
    # 运行脚本
    for script in scripts:
        print(f"\n{'='*40}")
        print(f"运行 {script}")
        print(f"{'='*40}")
        
        try:
            if script == "generate_plots.py":
                import generate_plots
            else:
                import generate_simple_plots
            print(f"✅ {script} 运行成功")
        except Exception as e:
            print(f"❌ {script} 运行失败: {e}")
            if script == "generate_plots.py":
                print("尝试运行简化版...")
                try:
                    import generate_simple_plots
                    print("✅ 简化版运行成功")
                except Exception as e2:
                    print(f"❌ 简化版也失败了: {e2}")
    
    print(f"\n{'='*60}")
    print("可视化生成完成！")
    print("生成的文件应该包括:")
    print("- method_comparison.png: 方法对比图")
    print("- weight_search_results.png: 权重搜索结果")
    print("- performance_comparison.png: 性能对比")
    print("- results_summary.png: 结果摘要")
    print("- latex_tables.tex: LaTeX表格模板")
    print(f"{'='*60}")

if __name__ == "__main__":
    run_visualization()
