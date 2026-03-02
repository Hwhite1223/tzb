"""
DKG知识图谱查询工具
基于1.md设计实现的DKG API调用工具
使用简单函数方式避免复杂的类继承
"""

import os
import json
import requests
from typing import Dict, Any


def get_student_profile(student_id: int) -> str:
    """
    获取学生档案信息
    
    Args:
        student_id: 学生ID
        
    Returns:
        JSON格式的学生档案信息
    """
    try:
        base_url = os.getenv('DKG_API_BASE_URL', 'http://127.0.0.1:5000')
        timeout = int(os.getenv('DKG_API_TIMEOUT', '30'))
        
        url = f"{base_url}/api/student/{student_id}"
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        return json.dumps(response.json(), ensure_ascii=False)
        
    except requests.exceptions.RequestException as e:
        # 如果API不可用，返回模拟数据
        mock_data = {
            "student_id": student_id,
            "name": f"学生_{student_id}",
            "grade": "高二",
            "knowledge_mastery": {
                "数学": 0.75,
                "物理": 0.68,
                "化学": 0.82
            },
            "learning_style": "视觉型学习者",
            "weak_areas": ["函数图像", "物理力学"],
            "note": "模拟数据 - DKG API不可用"
        }
        return json.dumps(mock_data, ensure_ascii=False)


def get_problem_details(problem_id: int) -> str:
    """
    获取题目详细信息
    
    Args:
        problem_id: 题目ID
        
    Returns:
        JSON格式的题目详细信息
    """
    try:
        base_url = os.getenv('DKG_API_BASE_URL', 'http://127.0.0.1:5000')
        timeout = int(os.getenv('DKG_API_TIMEOUT', '30'))
        
        url = f"{base_url}/api/problem/{problem_id}"
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        return json.dumps(response.json(), ensure_ascii=False)
        
    except requests.exceptions.RequestException as e:
        # 如果API不可用，返回模拟数据
        mock_data = {
            "problem_id": problem_id,
            "title": f"题目_{problem_id}",
            "content": "已知函数f(x) = x² + 2x + 1，求函数的最值。",
            "difficulty": 0.6,
            "subject": "数学",
            "topic": "二次函数",
            "skills_required": ["二次函数", "最值问题", "配方法"],
            "has_image": True,
            "image_path": f"./problem_images/{problem_id}.png",
            "note": "模拟数据 - DKG API不可用"
        }
        return json.dumps(mock_data, ensure_ascii=False)


def get_skill_details(skill_id: int) -> str:
    """
    获取技能详细信息
    
    Args:
        skill_id: 技能ID
        
    Returns:
        JSON格式的技能详细信息
    """
    try:
        base_url = os.getenv('DKG_API_BASE_URL', 'http://127.0.0.1:5000')
        timeout = int(os.getenv('DKG_API_TIMEOUT', '30'))
        
        url = f"{base_url}/api/skill/{skill_id}"
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        return json.dumps(response.json(), ensure_ascii=False)
        
    except requests.exceptions.RequestException as e:
        # 如果API不可用，返回模拟数据
        mock_data = {
            "skill_id": skill_id,
            "name": f"技能点_{skill_id}",
            "description": "这是一个数学技能点，涉及函数的理解和应用",
            "subject": "数学",
            "difficulty_level": 3,
            "prerequisites": ["基础代数", "函数概念"],
            "related_skills": [skill_id + 1, skill_id + 2],
            "note": "模拟数据 - DKG API不可用"
        }
        return json.dumps(mock_data, ensure_ascii=False)


def get_similar_skills(skill_id: int) -> str:
    """
    获取相似技能信息
    
    Args:
        skill_id: 技能ID
        
    Returns:
        JSON格式的相似技能列表
    """
    try:
        base_url = os.getenv('DKG_API_BASE_URL', 'http://127.0.0.1:5000')
        timeout = int(os.getenv('DKG_API_TIMEOUT', '30'))
        
        url = f"{base_url}/api/skill/{skill_id}/similar"
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        return json.dumps(response.json(), ensure_ascii=False)
        
    except requests.exceptions.RequestException as e:
        # 如果API不可用，返回模拟数据
        mock_data = {
            "skill_id": skill_id,
            "similar_skills": [
                {"id": skill_id + 1, "name": "相关技能1", "similarity": 0.85},
                {"id": skill_id + 2, "name": "相关技能2", "similarity": 0.78},
                {"id": skill_id + 3, "name": "相关技能3", "similarity": 0.72}
            ],
            "note": "模拟数据 - DKG API不可用"
        }
        return json.dumps(mock_data, ensure_ascii=False)
