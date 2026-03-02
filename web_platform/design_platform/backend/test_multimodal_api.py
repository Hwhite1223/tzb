#!/usr/bin/env python3
"""
测试多模态API的脚本
"""
import requests
import base64
import json
import os
from pathlib import Path

def test_multimodal_api():
    """测试多模态API"""
    
    # API端点
    api_url = "http://localhost:8000/api/v1/multimodal/analyze"
    
    # 测试图片路径
    image_path = Path(__file__).parent.parent / "frontend/public/pictures/problem_exaple.png"
    
    if not image_path.exists():
        print(f"❌ 测试图片不存在: {image_path}")
        return
    
    # 读取图片并转换为base64
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode('utf-8')
    
    # 构建请求数据
    request_data = {
        "image_base64": image_data,
        "problem_text": "请分析这个教育智能体系统的架构图，识别各个智能体模块的功能和协作关系。",
        "analysis_type": "full"
    }
    
    print("🚀 开始测试多模态API...")
    print(f"📍 API地址: {api_url}")
    print(f"🖼️ 图片大小: {len(image_data)} 字符")
    
    try:
        response = requests.post(
            api_url,
            json=request_data,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        print(f"📊 响应状态码: {response.status_code}")
        
        if response.ok:
            result = response.json()
            print("✅ API调用成功!")
            print(f"📝 响应数据: {json.dumps(result, indent=2, ensure_ascii=False)}")
        else:
            print(f"❌ API调用失败: {response.status_code}")
            print(f"📝 错误信息: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 连接失败: 请确保后端服务正在运行 (python -m uvicorn app.main:app --reload)")
    except requests.exceptions.Timeout:
        print("❌ 请求超时")
    except Exception as e:
        print(f"❌ 未知错误: {e}")

def test_api_status():
    """测试API状态"""
    status_url = "http://localhost:8000/api/v1/multimodal/status"
    
    try:
        response = requests.get(status_url, timeout=10)
        if response.ok:
            result = response.json()
            print(f"✅ 服务状态: {result}")
        else:
            print(f"❌ 状态检查失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 状态检查错误: {e}")

if __name__ == "__main__":
    print("🧪 多模态API测试")
    print("=" * 50)
    
    # 测试服务状态
    print("\n1. 测试服务状态...")
    test_api_status()
    
    # 测试API调用
    print("\n2. 测试API调用...")
    test_multimodal_api()
    
    print("\n✨ 测试完成!")
