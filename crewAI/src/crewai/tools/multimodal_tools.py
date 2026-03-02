"""
多模态图像分析工具
基于1.md设计实现的图像分析和多模态处理工具
使用简单函数方式避免复杂的类继承
"""

import os
import json
import base64
from typing import Dict, Any
import requests


def analyze_image_phase1(image_path: str) -> str:
    """
    阶段1：客观描述图像内容
    
    Args:
        image_path: 图像文件路径
        
    Returns:
        JSON格式的图像描述结果
    """
    try:
        if not os.path.exists(image_path):
            return json.dumps({
                "error": f"图像文件不存在: {image_path}",
                "analysis_phase": "phase1"
            }, ensure_ascii=False)
        
        # 获取API配置
        api_url = os.getenv('SILICON_MULTIMODAL_URL', 'https://api.siliconflow.cn/v1/')
        api_key = os.getenv('SILICON_MULTIMODAL_API_KEY')
        model = os.getenv('SILICON_MULTIMODAL_MODEL', 'Pro/Qwen/Qwen2.5-VL-7B-Instruct')
        
        if not api_key:
            return _generate_mock_image_description(image_path)
        
        # 编码图像
        with open(image_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "请客观详细地描述这张图片中的内容，包括文字、数学公式、几何图形、图表等所有可见元素。请保持客观中性，不要进行任何推理或解释。"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.1
        }
        
        response = requests.post(
            f"{api_url}chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        description = result['choices'][0]['message']['content']
        
        return json.dumps({
            "analysis_phase": "phase1",
            "image_path": image_path,
            "image_description": description,
            "status": "success"
        }, ensure_ascii=False)
        
    except Exception as e:
        return _generate_mock_image_description(image_path, str(e))


def analyze_image_phase2(problem_text: str, image_description: str) -> str:
    """
    阶段2：结合题目文本进行深度分析
    
    Args:
        problem_text: 题目文本内容
        image_description: 图像描述（来自阶段1）
        
    Returns:
        JSON格式的深度分析结果
    """
    try:
        # 获取API配置
        api_url = os.getenv('SILICON_MULTIMODAL_URL', 'https://api.siliconflow.cn/v1/')
        api_key = os.getenv('SILICON_MULTIMODAL_API_KEY')
        model = os.getenv('SILICON_MULTIMODAL_MODEL', 'deepseek-ai/DeepSeek-V3')
        
        if not api_key:
            return _generate_mock_deep_analysis(problem_text, image_description)
        
        prompt = f"""
基于以下信息进行深度分析：

题目文本：{problem_text}

图像描述：{image_description}

请分析：
1. 图像中涉及的主要知识技能点
2. 图像在解题过程中的作用和重要性
3. 可能的解题思路或方法
4. 学生在处理此类图像题目时可能遇到的困难

请以JSON格式返回结果，包含以下字段：
- identified_skills: 识别的知识技能点列表
- multimodal_role: 图像在解题中的作用描述
- solution_approach: 解题思路
- potential_difficulties: 可能的困难点
"""
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 1500,
            "temperature": 0.3
        }
        
        response = requests.post(
            f"{api_url}chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        analysis = result['choices'][0]['message']['content']
        
        return json.dumps({
            "analysis_phase": "phase2",
            "problem_text": problem_text,
            "image_description": image_description,
            "deep_analysis": analysis,
            "status": "success"
        }, ensure_ascii=False)
        
    except Exception as e:
        return _generate_mock_deep_analysis(problem_text, image_description, str(e))


def _generate_mock_image_description(image_path: str, error_msg: str = None) -> str:
    """生成模拟的图像描述"""
    mock_description = f"""
这是一张数学题目配图，图像路径为 {image_path}。
图像中包含了一个几何图形，可能是三角形或四边形。
图形上标注了一些字母和数字，表示各个顶点和边长。
图像还可能包含坐标轴或网格线作为辅助。
整体布局清晰，适合用于数学几何问题的解答。
"""
    
    result = {
        "analysis_phase": "phase1",
        "image_path": image_path,
        "image_description": mock_description.strip(),
        "status": "mock_data",
        "note": "模拟数据 - 多模态API不可用"
    }
    
    if error_msg:
        result["error"] = error_msg
    
    return json.dumps(result, ensure_ascii=False)


def _generate_mock_deep_analysis(problem_text: str, image_description: str, error_msg: str = None) -> str:
    """生成模拟的深度分析"""
    mock_analysis = {
        "identified_skills": ["几何图形识别", "空间想象能力", "图形与代数结合"],
        "multimodal_role": "图像提供了直观的几何信息，帮助学生理解题目中的空间关系和数量关系",
        "solution_approach": "通过观察图形特征，结合给定条件，运用几何定理或代数方法求解",
        "potential_difficulties": ["空间想象能力不足", "图形信息提取不准确", "几何与代数知识结合困难"]
    }
    
    result = {
        "analysis_phase": "phase2",
        "problem_text": problem_text,
        "image_description": image_description,
        "deep_analysis": json.dumps(mock_analysis, ensure_ascii=False),
        "status": "mock_data",
        "note": "模拟数据 - 多模态API不可用"
    }
    
    if error_msg:
        result["error"] = error_msg
    
    return json.dumps(result, ensure_ascii=False)
