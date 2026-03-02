#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复Web平台依赖问题
"""

import subprocess
import sys
import os

def install_gymnasium():
    """安装Gymnasium替代Gym"""
    try:
        print("🔧 安装Gymnasium...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "gymnasium"])
        print("✅ Gymnasium安装成功")
    except subprocess.CalledProcessError as e:
        print(f"❌ Gymnasium安装失败: {e}")

def check_dependencies():
    """检查依赖"""
    try:
        import gymnasium
        print("✅ Gymnasium可用")
    except ImportError:
        print("❌ Gymnasium不可用")
        install_gymnasium()
    
    try:
        from app.services.edusim_evaluation_service import EduSimEvaluationService
        print("✅ EduSim评估服务可用")
    except ImportError as e:
        print(f"⚠️ EduSim评估服务不可用: {e}")
        print("这是正常的，因为EduSim模块可能未安装")

def main():
    """主函数"""
    print("🔧 修复Web平台依赖问题...")
    
    # 切换到正确的目录
    backend_dir = "web_platform/design_platform/backend"
    if os.path.exists(backend_dir):
        os.chdir(backend_dir)
        print(f"📁 切换到目录: {os.getcwd()}")
    
    check_dependencies()
    
    print("\n🎯 修复完成！现在可以尝试重新启动Web平台:")
    print("python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")

if __name__ == "__main__":
    main()
