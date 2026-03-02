"""
直接调用版本的工具函数
不依赖CrewAI框架的@tool装饰器
"""

import os
import json
import base64
import requests
from typing import Dict, Any

def read_text_file_direct(file_path: str) -> str:
    """
    直接读取文本文件内容
    """
    try:
        # 处理路径：如果是相对路径，添加question目录前缀
        if not os.path.isabs(file_path) and not file_path.startswith('question/'):
            full_path = os.path.join('question', file_path)
        else:
            full_path = file_path
            
        if not os.path.exists(full_path):
            return f"错误：文件不存在 - {full_path} (原路径: {file_path})"
        
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"读取文件失败：{str(e)}"

def analyze_image_direct(image_path: str, question_text: str = None) -> str:
    """
    直接分析图像
    """
    try:
        # 处理路径
        if not os.path.isabs(image_path) and not image_path.startswith('question/'):
            full_path = os.path.join('question', image_path)
        else:
            full_path = image_path
            
        if not os.path.exists(full_path):
            return f"错误：图片文件不存在 - {full_path}"
        
        # 读取图片并编码
        with open(full_path, 'rb') as f:
            image_data = f.read()
        
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # 准备API调用
        api_key = os.getenv('OPENAI_API_KEY')
        api_base = os.getenv('OPENAI_API_BASE_URL')
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        # 构建请求
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"""Please analyze the mathematical problem in this image.
                        
                        {f'Question text content: {question_text}' if question_text else ''}
                        
                        Please describe in detail:
                        1. Text content in the image
                        2. Mathematical expressions or diagrams
                        3. Problem requirements and options
                        4. Solution approach analysis"""
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_base64}"
                        }
                    }
                ]
            }
        ]
        
        payload = {
            "model": "Pro/Qwen/Qwen2.5-VL-7B-Instruct",
            "messages": messages,
            "max_tokens": 2000,
            "temperature": 0.3
        }
        
        response = requests.post(
            f"{api_base}chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return f"API调用失败：{response.status_code} - {response.text}"
            
    except Exception as e:
        return f"图像分析失败：{str(e)}"

def analyze_question_files_direct(text_file_path: str, image_file_path: str) -> Dict[str, Any]:
    """
    直接综合分析题目的文本文件和图片文件
    """
    try:
        # 读取文本文件
        question_text = read_text_file_direct(text_file_path)
        
        if question_text.startswith("错误："):
            return {
                "error": question_text,
                "success": False
            }
        
        # 分析图片
        image_analysis = analyze_image_direct(image_file_path, question_text)
        
        # 组合结果
        result = {
            "success": True,
            "question_text": question_text,
            "image_analysis": image_analysis,
            "file_info": {
                "text_file": text_file_path,
                "image_file": image_file_path
            }
        }
        
        return result
        
    except Exception as e:
        return {
            "error": f"分析题目文件失败：{str(e)}",
            "success": False
        }

def get_student_profile_direct(student_id: int) -> Dict[str, Any]:
    """
    直接获取学生档案（模拟数据）
    """
    # 模拟学生数据
    return {
        "student_id": student_id,
        "inferred_traits": {
            "learning_rate": 1.186977453549995,
            "perseverance": 6,
            "curiosity": 0.11309834182732348,
            "ability_vector": None,
            "learning_style": None,
            "progress_rate": 0.0
        },
        "knowledge_summary": {
            "strongest_skills": [
                {"skill_name": "Equation Solving More Than Two Steps", "mastery": 1.0},
                {"skill_name": "Order of Operations All", "mastery": 1.0},
                {"skill_name": "Volume Sphere", "mastery": 1.0},
                {"skill_name": "Volume Rectangular Prism", "mastery": 1.0},
                {"skill_name": "Volume Cylinder", "mastery": 1.0}
            ],
            "weakest_skills": [
                {"skill_name": "Number Line", "mastery": 0.0},
                {"skill_name": "Range", "mastery": 0.0},
                {"skill_name": "Interior Angles Triangle", "mastery": 0.0},
                {"skill_name": "Angles on Parallel Lines Cut by a Transversal", "mastery": 0.0},
                {"skill_name": "Reading a Ruler or Scale", "mastery": 0.0}
            ]
        },
        "recent_activity": []
    }

def get_problem_details_direct(problem_id: int) -> Dict[str, Any]:
    """
    直接获取题目详情（模拟数据）
    """
    return {
        "type": "problem",
        "problem_id": problem_id,
        "difficulty": 0.432,
        "required_skills": ["Addition and Subtraction Positive Decimals"]
    }
