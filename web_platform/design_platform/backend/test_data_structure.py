#!/usr/bin/env python3
"""
测试多模态API返回的数据结构
"""

import requests
import json
import base64
import os

def test_multimodal_api():
    """测试多模态API的数据结构"""
    
    # 读取测试图片
    image_path = "test_image.jpg"
    if not os.path.exists(image_path):
        print("❌ 测试图片不存在，创建一个简单的测试请求")
        # 使用一个简单的base64编码测试
        test_image_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    else:
        with open(image_path, "rb") as f:
            test_image_b64 = base64.b64encode(f.read()).decode('utf-8')
    
    # 构建请求数据
    request_data = {
        "image_base64": test_image_b64,
        "problem_text": "这是一个测试数学题",
        "analysis_type": "description"
    }
    
    try:
        # 发送请求
        response = requests.post(
            "http://localhost:8000/api/v1/multimodal/analyze",
            json=request_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API调用成功")
            print("📊 返回数据结构:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            # 分析数据结构
            print("\n🔍 数据结构分析:")
            print(f"- success: {result.get('success')}")
            print(f"- message: {result.get('message')}")
            print(f"- data类型: {type(result.get('data'))}")
            
            if result.get('data'):
                data = result['data']
                print(f"- data内容: {data}")
                print(f"- data.image_description类型: {type(data.get('image_description'))}")
                print(f"- data.latex_formulas类型: {type(data.get('latex_formulas'))}")
                print(f"- data.key_elements类型: {type(data.get('key_elements'))}")
                
        else:
            print(f"❌ API调用失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")

if __name__ == "__main__":
    test_multimodal_api()
