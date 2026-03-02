#!/usr/bin/env python3
"""
安全的项目清理脚本
只清理确定安全的垃圾文件，不会删除任何代码目录
"""

import os
import shutil
import sys
from pathlib import Path

def get_project_root():
    """获取项目根目录"""
    current_dir = Path(__file__).parent.parent
    return current_dir

def get_directory_size(path):
    """获取目录大小（MB）"""
    total_size = 0
    try:
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                if os.path.exists(filepath):
                    total_size += os.path.getsize(filepath)
    except (OSError, FileNotFoundError):
        pass
    return total_size / (1024 * 1024)  # 转换为MB

def cleanup_wandb_logs():
    """清理wandb日志文件"""
    project_root = get_project_root()
    wandb_dirs = [
        project_root / "wandb",
        project_root / "Cognitive_diagnosis_path_planning" / "wandb"
    ]
    
    total_cleaned = 0
    for wandb_dir in wandb_dirs:
        if wandb_dir.exists():
            size_before = get_directory_size(wandb_dir)
            print(f"清理wandb目录: {wandb_dir} (大小: {size_before:.1f}MB)")
            response = input(f"确认删除wandb日志目录? (y/N): ")
            if response.lower() == 'y':
                shutil.rmtree(wandb_dir)
                total_cleaned += size_before
                print(f"已删除 ({size_before:.1f}MB)")
            else:
                print("跳过")
    
    return total_cleaned

def cleanup_pycache():
    """清理Python缓存文件"""
    project_root = get_project_root()
    total_cleaned = 0
    
    pycache_dirs = list(project_root.rglob("__pycache__"))
    if pycache_dirs:
        print(f"发现 {len(pycache_dirs)} 个Python缓存目录")
        response = input("确认删除所有Python缓存? (y/N): ")
        if response.lower() == 'y':
            for pycache_dir in pycache_dirs:
                if pycache_dir.is_dir():
                    size = get_directory_size(pycache_dir)
                    shutil.rmtree(pycache_dir)
                    total_cleaned += size
            print(f"已删除所有Python缓存 ({total_cleaned:.1f}MB)")
        else:
            print("跳过Python缓存清理")
    
    return total_cleaned

def cleanup_temp_files():
    """清理临时文件"""
    project_root = get_project_root()
    temp_patterns = ["*.tmp", "*.temp", "*.log", "*.bak", "*.backup", "*.old"]
    
    temp_files = []
    for pattern in temp_patterns:
        temp_files.extend(project_root.rglob(pattern))
    
    # 过滤掉重要的日志文件
    safe_temp_files = []
    for file_path in temp_files:
        if not any(important in str(file_path) for important in ['git', 'npm', 'yarn']):
            safe_temp_files.append(file_path)
    
    if safe_temp_files:
        total_size = sum(f.stat().st_size for f in safe_temp_files if f.exists()) / (1024 * 1024)
        print(f"发现 {len(safe_temp_files)} 个临时文件 (总大小: {total_size:.1f}MB)")
        
        # 显示较大的文件
        large_files = [f for f in safe_temp_files if f.exists() and f.stat().st_size > 1024*1024]  # >1MB
        if large_files:
            print("较大的临时文件:")
            for f in large_files:
                size = f.stat().st_size / (1024 * 1024)
                print(f"  - {f} ({size:.1f}MB)")
        
        response = input("确认删除这些临时文件? (y/N): ")
        if response.lower() == 'y':
            for file_path in safe_temp_files:
                if file_path.exists():
                    file_path.unlink()
            print(f"已删除临时文件 ({total_size:.1f}MB)")
            return total_size
        else:
            print("跳过临时文件清理")
    
    return 0

def check_large_files():
    """检查大文件但不删除"""
    project_root = get_project_root()
    large_files = []
    
    # 检查模型文件
    model_patterns = ["*.pkl", "*.pth", "*.pt", "*.model", "*.joblib"]
    for pattern in model_patterns:
        for file_path in project_root.rglob(pattern):
            if file_path.exists():
                size = file_path.stat().st_size / (1024 * 1024)  # MB
                if size > 1:  # 大于1MB
                    large_files.append((file_path, size))
    
    if large_files:
        print(f"\n发现 {len(large_files)} 个大型模型文件:")
        total_size = 0
        for file_path, size in large_files:
            print(f"  - {file_path} ({size:.1f}MB)")
            total_size += size
        print(f"总大小: {total_size:.1f}MB")
        print("注意: 这些模型文件通常不需要版本控制，但可能包含重要的训练结果")
        print("建议手动检查后决定是否需要保留")

def main():
    """主函数"""
    print("🧹 安全项目清理工具")
    print("=" * 50)
    print("注意: 此工具只会清理确定安全的垃圾文件")
    print("不会自动删除任何代码目录或重要文件")
    print("=" * 50)
    
    total_cleaned = 0
    
    # 1. 清理wandb日志
    print("\n1. 检查wandb日志文件...")
    total_cleaned += cleanup_wandb_logs()
    
    # 2. 清理Python缓存
    print("\n2. 检查Python缓存...")
    total_cleaned += cleanup_pycache()
    
    # 3. 清理临时文件
    print("\n3. 检查临时文件...")
    total_cleaned += cleanup_temp_files()
    
    # 4. 检查大文件（不删除）
    print("\n4. 检查大型文件...")
    check_large_files()
    
    print("\n" + "=" * 50)
    if total_cleaned > 0:
        print(f"✅ 清理完成！总共释放空间: {total_cleaned:.1f}MB")
    else:
        print("✅ 检查完成！没有删除任何文件")
    
    print("\n注意事项:")
    print("- Cognitive_diagnosis_path_planning 目录已保留")
    print("- 所有模型文件已保留，请手动检查")
    print("- 如需进一步清理，请手动操作")

if __name__ == "__main__":
    main()
