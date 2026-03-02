"""
认知诊断模型工具
基于1.md设计实现的神经认知诊断(NCD)模型调用工具
使用@tool装饰器适配crewAI框架
"""

import os
import json
import requests
import random
import numpy as np
from typing import List, Dict, Any
from crewai.tools import tool


@tool
def run_cognitive_diagnosis(student_data: str, problem_data: str, multimodal_data: str = "") -> str:
    """
    运行认知诊断模型进行量化分析
    
    Args:
        student_data: 学生数据（JSON字符串）
        problem_data: 题目数据（JSON字符串）
        multimodal_data: 多模态分析数据（JSON字符串，可选）
        
    Returns:
        JSON格式的诊断结果
    """
    try:
        # 解析输入数据
        student_info = json.loads(student_data) if isinstance(student_data, str) else student_data
        problem_info = json.loads(problem_data) if isinstance(problem_data, str) else problem_data
        
        multimodal_info = {}
        if multimodal_data:
            try:
                multimodal_info = json.loads(multimodal_data) if isinstance(multimodal_data, str) else multimodal_data
            except:
                multimodal_info = {}
        
        # 尝试调用真实的NCD模型API
        model_api_url = os.getenv('NCD_MODEL_API_URL', 'http://127.0.0.1:8080')
        model_api_key = os.getenv('MODEL_API_KEY', '')
        
        if model_api_url != 'http://127.0.0.1:8080':  # 如果配置了真实API
            try:
                return _call_real_ncd_model(student_info, problem_info, multimodal_info, model_api_url, model_api_key)
            except Exception as e:
                print(f"真实模型API调用失败，使用模拟数据: {e}")
        
        # 生成模拟诊断结果
        return _generate_enhanced_mock_diagnosis(student_info, problem_info, multimodal_info)
        
    except Exception as e:
        return json.dumps({
            "error": f"认知诊断失败: {str(e)}",
            "status": "error"
        }, ensure_ascii=False)


def _call_real_ncd_model(student_info: Dict, problem_info: Dict, multimodal_info: Dict, 
                        api_url: str, api_key: str) -> str:
    """调用真实的NCD模型API"""
    
    # 构建增强的embedding向量
    student_embedding = _build_student_embedding(student_info, multimodal_info)
    problem_embedding = _build_problem_embedding(problem_info, multimodal_info)
    
    payload = {
        "student_embedding": student_embedding,
        "problem_embedding": problem_embedding,
        "additional_features": {
            "student_id": student_info.get('student_id'),
            "problem_id": problem_info.get('problem_id'),
            "difficulty": problem_info.get('difficulty', 0.5),
            "problem_type": problem_info.get('subject', 'unknown'),
            "has_multimodal": bool(multimodal_info)
        },
        "model_config": {
            "temperature": 0.1,
            "return_confidence": True,
            "return_explanations": True
        }
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    response = requests.post(
        f"{api_url}/api/ncd/diagnose",
        json=payload,
        headers=headers,
        timeout=60
    )
    response.raise_for_status()
    
    result = response.json()
    
    # 格式化返回结果
    diagnosis_result = {
        "mastery_vector": result.get("mastery_vector", []),
        "confidence_scores": result.get("confidence_scores", []),
        "skill_probabilities": result.get("skill_probabilities", {}),
        "overall_score": result.get("overall_score", 0.0),
        "weak_skills": result.get("weak_skills", []),
        "strong_skills": result.get("strong_skills", []),
        "model_explanations": result.get("explanations", ""),
        "diagnosis_metadata": {
            "model_version": result.get("model_version", "unknown"),
            "processing_time": result.get("processing_time", 0),
            "data_quality_score": result.get("data_quality_score", 0.0),
            "api_source": "real_model"
        }
    }
    
    return json.dumps(diagnosis_result, ensure_ascii=False)


def _build_student_embedding(student_info: Dict, multimodal_info: Dict) -> List[float]:
    """构建学生的增强embedding向量"""
    # 这里是示例实现，实际中需要根据具体的embedding方法
    base_embedding = [0.5] * 128  # 基础embedding
    
    # 根据学生信息调整embedding
    if 'knowledge_mastery' in student_info:
        mastery = student_info['knowledge_mastery']
        if isinstance(mastery, dict):
            # 将学科掌握度融入embedding
            subjects = ['数学', '物理', '化学']
            for i, subject in enumerate(subjects):
                if subject in mastery:
                    base_embedding[i] = float(mastery[subject])
    
    return base_embedding


def _build_problem_embedding(problem_info: Dict, multimodal_info: Dict) -> List[float]:
    """构建题目的增强embedding向量"""
    base_embedding = [0.5] * 128  # 基础embedding
    
    # 根据题目信息调整embedding
    if 'difficulty' in problem_info:
        base_embedding[0] = float(problem_info['difficulty'])
    
    if 'skills_required' in problem_info:
        skills = problem_info['skills_required']
        if isinstance(skills, list):
            # 技能数量影响复杂度
            base_embedding[1] = min(len(skills) / 10.0, 1.0)
    
    # 如果有多模态信息，增强embedding
    if multimodal_info and 'identified_skills' in multimodal_info:
        base_embedding[2] = 0.8  # 表示包含视觉信息
    
    return base_embedding


def _generate_enhanced_mock_diagnosis(student_info: Dict, problem_info: Dict, multimodal_info: Dict) -> str:
    """生成增强的模拟诊断结果"""
    
    # 基于学生信息生成个性化的诊断
    student_id = student_info.get('student_id', 0)
    problem_id = problem_info.get('problem_id', 0)
    
    # 使用学生ID作为随机种子，确保结果一致性
    random.seed(student_id + problem_id)
    np.random.seed(student_id + problem_id)
    
    # 生成知识掌握度向量
    num_skills = 10
    base_mastery = np.random.uniform(0.3, 0.8, num_skills)
    
    # 根据学生历史表现调整
    if 'knowledge_mastery' in student_info:
        mastery_info = student_info['knowledge_mastery']
        if isinstance(mastery_info, dict):
            # 根据已知掌握度调整
            overall_level = np.mean(list(mastery_info.values()))
            base_mastery = base_mastery * (0.5 + overall_level * 0.5)
    
    # 根据题目难度调整
    difficulty = problem_info.get('difficulty', 0.5)
    if difficulty > 0.7:  # 难题
        base_mastery = base_mastery * 0.8  # 降低掌握度预测
    
    mastery_vector = base_mastery.tolist()
    confidence_scores = (base_mastery + np.random.uniform(-0.1, 0.1, num_skills)).tolist()
    confidence_scores = [max(0, min(1, c)) for c in confidence_scores]  # 限制在[0,1]
    
    # 识别薄弱和强项技能
    weak_threshold = 0.6
    strong_threshold = 0.8
    
    weak_skills = []
    strong_skills = []
    skill_names = ['代数运算', '几何图形', '函数概念', '数据分析', '逻辑推理', 
                   '空间想象', '数学建模', '计算能力', '问题理解', '解题策略']
    
    for i, (skill_name, mastery) in enumerate(zip(skill_names, mastery_vector)):
        if mastery < weak_threshold:
            weak_skills.append(f"{skill_name}(掌握度: {mastery:.2f})")
        elif mastery > strong_threshold:
            strong_skills.append(f"{skill_name}(掌握度: {mastery:.2f})")
    
    # 生成技能概率字典
    skill_probabilities = {skill_names[i]: mastery_vector[i] for i in range(len(skill_names))}
    
    # 综合评分
    overall_score = np.mean(mastery_vector)
    
    # 生成解释
    explanations = _generate_diagnostic_explanations(
        student_info, problem_info, multimodal_info, 
        weak_skills, strong_skills, overall_score
    )
    
    # 构建完整的诊断结果
    diagnosis_result = {
        "mastery_vector": mastery_vector,
        "confidence_scores": confidence_scores,
        "skill_probabilities": skill_probabilities,
        "overall_score": overall_score,
        "weak_skills": weak_skills,
        "strong_skills": strong_skills,
        "model_explanations": explanations,
        "diagnosis_metadata": {
            "model_version": "enhanced_mock_v1.0",
            "processing_time": random.uniform(0.5, 2.0),
            "data_quality_score": random.uniform(0.75, 0.95),
            "api_source": "mock_data",
            "has_multimodal_enhancement": bool(multimodal_info),
            "diagnosis_timestamp": json.dumps({"note": "模拟数据，实际部署时将调用真实NCD模型"})
        },
        "recommendations": _generate_learning_recommendations(weak_skills, strong_skills)
    }
    
    return json.dumps(diagnosis_result, ensure_ascii=False)


def _generate_diagnostic_explanations(student_info: Dict, problem_info: Dict, multimodal_info: Dict,
                                    weak_skills: List[str], strong_skills: List[str], overall_score: float) -> str:
    """生成诊断解释"""
    
    explanations = []
    
    # 总体评价
    if overall_score >= 0.8:
        explanations.append("学生整体知识掌握情况良好，具备解决该类问题的基础能力。")
    elif overall_score >= 0.6:
        explanations.append("学生知识掌握情况中等，在某些领域还需要加强练习。")
    else:
        explanations.append("学生在多个知识点上存在薄弱环节，需要系统性的复习和强化。")
    
    # 强项分析
    if strong_skills:
        explanations.append(f"学生的优势领域包括：{', '.join([s.split('(')[0] for s in strong_skills[:3]])}。")
    
    # 薄弱环节分析
    if weak_skills:
        explanations.append(f"需要重点关注的薄弱环节：{', '.join([s.split('(')[0] for s in weak_skills[:3]])}。")
    
    # 多模态信息分析
    if multimodal_info:
        explanations.append("题目包含图像信息，建议加强图形理解和空间想象能力的训练。")
    
    # 题目特定建议
    difficulty = problem_info.get('difficulty', 0.5)
    if difficulty > 0.7:
        explanations.append("该题目难度较高，建议先巩固基础知识再尝试挑战。")
    
    return " ".join(explanations)


def _generate_learning_recommendations(weak_skills: List[str], strong_skills: List[str]) -> List[Dict[str, str]]:
    """生成学习建议"""
    
    recommendations = []
    
    # 基于薄弱技能的建议
    for skill in weak_skills[:3]:  # 只取前3个薄弱技能
        skill_name = skill.split('(')[0]
        recommendations.append({
            "type": "improvement",
            "skill": skill_name,
            "recommendation": f"建议针对{skill_name}进行专项练习，可以通过基础题目逐步提升。",
            "priority": "high"
        })
    
    # 基于强项技能的建议
    for skill in strong_skills[:2]:  # 只取前2个强项技能
        skill_name = skill.split('(')[0]
        recommendations.append({
            "type": "enhancement",
            "skill": skill_name,
            "recommendation": f"可以利用{skill_name}的优势，尝试更具挑战性的综合题目。",
            "priority": "medium"
        })
    
    return recommendations
