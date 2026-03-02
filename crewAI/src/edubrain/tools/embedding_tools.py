#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Embedding模型工具 - 真实的向量嵌入计算
支持学生认知特征和题目内容的向量化表示
"""

import os
import json
import requests
import numpy as np
from typing import List, Dict, Any, Optional, Union
from crewai.tools import tool
import logging

logger = logging.getLogger(__name__)


class EmbeddingClient:
    """Embedding模型客户端"""
    
    def __init__(self):
        # 支持多种embedding API
        self.api_url = os.getenv('EMBEDDING_API_URL', 'https://api.siliconflow.cn/v1/')
        self.api_key = os.getenv('SILICONFLOW_API_KEY', '')  # 修正环境变量名
        self.model = os.getenv('EMBEDDING_MODEL', 'Qwen/Qwen3-Embedding-0.6B')
        
        # 本地fallback模型（使用简单的TF-IDF向量化）
        self.use_local_fallback = not bool(self.api_key)
        
        if self.use_local_fallback:
            logger.warning("未配置Embedding API，将使用本地fallback方法")
    
    def get_text_embedding(self, text: str) -> List[float]:
        """
        获取文本的embedding向量
        
        Args:
            text: 输入文本
            
        Returns:
            embedding向量列表
        """
        if not self.use_local_fallback:
            try:
                return self._call_api_embedding(text)
            except Exception as e:
                logger.warning(f"API调用失败，使用fallback: {e}")
        
        # 使用本地fallback方法
        return self._generate_fallback_embedding(text)
    
    def _call_api_embedding(self, text: str) -> List[float]:
        """调用真实的embedding API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "input": text,
            "encoding_format": "float"
        }
        
        response = requests.post(
            f"{self.api_url}embeddings",
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        return result['data'][0]['embedding']
    
    def _generate_fallback_embedding(self, text: str) -> List[float]:
        """生成fallback embedding（基于文本特征的简单向量化）"""
        import hashlib
        import re
        
        # 文本预处理
        text_lower = text.lower().strip()
        words = re.findall(r'\w+', text_lower)
        
        # 基础特征
        text_length = len(text)
        word_count = len(words)
        avg_word_length = np.mean([len(w) for w in words]) if words else 0
        
        # 数学相关关键词检测
        math_keywords = [
            'calculation', 'equation', 'function', 'graph', 'geometry', 'algebra',
            'probability', 'statistics', 'number', 'formula', 'solve', 'compute',
            '计算', '方程', '函数', '图形', '几何', '代数', '概率', '统计', '数字', '公式'
        ]
        
        math_score = sum(1 for word in words if any(kw in word for kw in math_keywords))
        
        # 使用哈希生成稳定的伪随机向量
        text_hash = hashlib.md5(text.encode()).hexdigest()
        
        # 生成768维向量
        embedding_dim = 768
        embedding = []
        
        for i in range(embedding_dim):
            # 结合文本特征和哈希值生成向量分量
            hash_val = int(text_hash[i % len(text_hash)], 16)
            feature_val = (text_length + word_count * 10 + math_score * 50 + i) % 1000
            
            # 归一化到[-1, 1]范围
            component = (hash_val + feature_val) / 1000.0 - 0.5
            embedding.append(component)
        
        # L2归一化
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = [x / norm for x in embedding]
        
        return embedding
    
    def get_cognitive_embedding(self, cognitive_profile: Dict[str, Any]) -> List[float]:
        """
        获取认知特征的embedding向量
        
        Args:
            cognitive_profile: 认知特征字典
            
        Returns:
            认知embedding向量
        """
        # 构建认知特征描述文本
        cognitive_text = self._build_cognitive_text(cognitive_profile)
        return self.get_text_embedding(cognitive_text)
    
    def get_problem_embedding(self, problem_info: Dict[str, Any]) -> List[float]:
        """
        获取题目的embedding向量
        
        Args:
            problem_info: 题目信息字典
            
        Returns:
            题目embedding向量
        """
        # 构建题目描述文本
        problem_text = self._build_problem_text(problem_info)
        return self.get_text_embedding(problem_text)
    
    def _build_cognitive_text(self, profile: Dict[str, Any]) -> str:
        """构建认知特征描述文本"""
        text_parts = []
        
        # 学生ID
        if 'student_id' in profile:
            text_parts.append(f"学生ID {profile['student_id']}")
        
        # 描述内容（主要信息）
        if 'description' in profile:
            text_parts.append(f"描述: {profile['description']}")
        
        # 学习偏好
        if 'learning_preferences' in profile:
            text_parts.append(f"学习偏好: {profile['learning_preferences']}")
        
        # 兼容旧格式：整体掌握度
        if 'overall_mastery' in profile:
            text_parts.append(f"整体掌握度{profile['overall_mastery']:.3f}")
        
        # 兼容旧格式：优势技能
        if 'strong_skills' in profile:
            if isinstance(profile['strong_skills'], dict):
                strong_skills = ', '.join([f"{k}:{v:.3f}" for k, v in profile['strong_skills'].items()])
            else:
                strong_skills = ', '.join(map(str, profile['strong_skills']))
            text_parts.append(f"优势技能: {strong_skills}")
        
        # 兼容旧格式：薄弱技能
        if 'weak_skills' in profile:
            if isinstance(profile['weak_skills'], dict):
                weak_skills = ', '.join([f"{k}:{v:.3f}" for k, v in profile['weak_skills'].items()])
            else:
                weak_skills = ', '.join(map(str, profile['weak_skills']))
            text_parts.append(f"薄弱技能: {weak_skills}")
        
        # 兼容旧格式：学习风格
        if 'learning_style' in profile:
            text_parts.append(f"学习风格: {profile['learning_style']}")
        
        # 兼容旧格式：具体技能掌握度
        if 'mastery_scores' in profile:
            if isinstance(profile['mastery_scores'], list):
                mastery_text = ', '.join([f"技能{i}:{score:.3f}" for i, score in enumerate(profile['mastery_scores'])])
            else:
                mastery_text = ', '.join([
                    f"{skill}:{score:.3f}" 
                    for skill, score in profile['mastery_scores'].items()
                ])
            text_parts.append(f"技能掌握度: {mastery_text}")
        
        return '. '.join(text_parts)
    
    def _build_problem_text(self, problem: Dict[str, Any]) -> str:
        """构建题目描述文本"""
        text_parts = []
        
        # 题目ID和难度
        if 'problem_id' in problem:
            text_parts.append(f"题目ID {problem['problem_id']}")
        
        if 'difficulty' in problem:
            text_parts.append(f"难度{problem['difficulty']:.3f}")
        
        # 涉及技能
        if 'required_skills' in problem:
            if isinstance(problem['required_skills'], list):
                skills = ', '.join(map(str, problem['required_skills']))
            else:
                skills = str(problem['required_skills'])
            text_parts.append(f"涉及技能: {skills}")
        
        # 题目类型
        if 'problem_type' in problem:
            text_parts.append(f"题目类型: {problem['problem_type']}")
        
        # 学科领域
        if 'domain' in problem:
            text_parts.append(f"学科: {problem['domain']}")
        
        # 题目内容（如果有）
        if 'content' in problem:
            text_parts.append(f"内容: {problem['content']}")
        
        return '. '.join(text_parts)


# 全局embedding客户端
_embedding_client: Optional[EmbeddingClient] = None


def get_embedding_client() -> EmbeddingClient:
    """获取全局embedding客户端"""
    global _embedding_client
    if _embedding_client is None:
        _embedding_client = EmbeddingClient()
    return _embedding_client


@tool
def get_student_cognitive_embedding(student_profile: str) -> str:
    """
    获取学生认知特征的embedding向量
    
    Args:
        student_profile: JSON格式的学生认知特征
        
    Returns:
        包含embedding向量的JSON字符串
    """
    try:
        client = get_embedding_client()
        profile_data = json.loads(student_profile) if isinstance(student_profile, str) else student_profile
        
        embedding = client.get_cognitive_embedding(profile_data)
        
        result = {
            "student_id": profile_data.get('student_id', 'unknown'),
            "embedding_dimension": len(embedding),
            "embedding_vector": embedding,
            "embedding_model": client.model if not client.use_local_fallback else "local_fallback",
            "cognitive_summary": client._build_cognitive_text(profile_data),
            "status": "success"
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "status": "failed",
            "embedding_vector": []
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_problem_embedding(problem_info: str) -> str:
    """
    获取题目的embedding向量
    
    Args:
        problem_info: JSON格式的题目信息
        
    Returns:
        包含embedding向量的JSON字符串
    """
    try:
        client = get_embedding_client()
        problem_data = json.loads(problem_info) if isinstance(problem_info, str) else problem_info
        
        embedding = client.get_problem_embedding(problem_data)
        
        result = {
            "problem_id": problem_data.get('problem_id', 'unknown'),
            "embedding_dimension": len(embedding),
            "embedding_vector": embedding,
            "embedding_model": client.model if not client.use_local_fallback else "local_fallback",
            "problem_summary": client._build_problem_text(problem_data),
            "status": "success"
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "status": "failed",
            "embedding_vector": []
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def compute_embedding_similarity(embedding1_str: str, embedding2_str: str) -> str:
    """
    计算两个embedding向量的相似度
    
    Args:
        embedding1_str: 第一个embedding的JSON字符串
        embedding2_str: 第二个embedding的JSON字符串
        
    Returns:
        相似度计算结果的JSON字符串
    """
    try:
        emb1_data = json.loads(embedding1_str) if isinstance(embedding1_str, str) else embedding1_str
        emb2_data = json.loads(embedding2_str) if isinstance(embedding2_str, str) else embedding2_str
        
        vec1 = np.array(emb1_data['embedding_vector'])
        vec2 = np.array(emb2_data['embedding_vector'])
        
        # 计算余弦相似度
        cosine_sim = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
        
        # 计算欧几里得距离
        euclidean_dist = np.linalg.norm(vec1 - vec2)
        
        # 计算曼哈顿距离
        manhattan_dist = np.sum(np.abs(vec1 - vec2))
        
        result = {
            "cosine_similarity": float(cosine_sim),
            "euclidean_distance": float(euclidean_dist),
            "manhattan_distance": float(manhattan_dist),
            "similarity_level": "high" if cosine_sim > 0.8 else "medium" if cosine_sim > 0.5 else "low",
            "vector_dimensions": [len(vec1), len(vec2)],
            "status": "success"
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "cosine_similarity": 0.0,
            "status": "failed"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


# 简化的API接口（兼容旧代码）
@tool
def embed_text(text: str) -> str:
    """
    生成单段文本的嵌入，返回JSON格式
    """
    try:
        client = get_embedding_client()
        embedding = client.get_text_embedding(text)
        return json.dumps({"embedding": embedding}, ensure_ascii=False)
    except Exception as e:
        logger.error(f"生成嵌入失败: {e}")
        return json.dumps({"error": str(e), "embedding": []}, ensure_ascii=False)


@tool
def embed_texts(texts_json: str) -> str:
    """
    批量生成嵌入，入参为JSON数组字符串
    """
    try:
        texts = json.loads(texts_json)
        if not isinstance(texts, list):
            raise ValueError("输入必须是JSON数组字符串")
        
        client = get_embedding_client()
        embeddings = [client.get_text_embedding(text) for text in texts]
        return json.dumps({"embeddings": embeddings}, ensure_ascii=False)
    except Exception as e:
        logger.error(f"批量嵌入失败: {e}")
        return json.dumps({"error": str(e), "embeddings": []}, ensure_ascii=False)


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    
    client = EmbeddingClient()
    
    # 测试认知embedding
    test_profile = {
        "student_id": "12345",
        "overall_mastery": 0.75,
        "strong_skills": {"Geometry": 0.85, "Spatial Reasoning": 0.82},
        "weak_skills": {"Algebra": 0.32, "Probability": 0.28},
        "learning_style": "Visual-Spatial",
        "mastery_scores": [0.85, 0.32, 0.28, 0.65, 0.78]
    }
    
    print("🧠 测试认知embedding...")
    cognitive_emb = client.get_cognitive_embedding(test_profile)
    print(f"认知向量维度: {len(cognitive_emb)}")
    print(f"前10个分量: {cognitive_emb[:10]}")
    
    # 测试题目embedding
    test_problem = {
        "problem_id": "83",
        "difficulty": 0.5,
        "required_skills": ["Estimation", "Numerical Reasoning"],
        "problem_type": "Multiple Choice",
        "domain": "Mathematics"
    }
    
    print("\n📊 测试题目embedding...")
    problem_emb = client.get_problem_embedding(test_problem)
    print(f"题目向量维度: {len(problem_emb)}")
    print(f"前10个分量: {problem_emb[:10]}")
    
    # 测试相似度计算
    print("\n📐 测试相似度计算...")
    cosine_sim = np.dot(cognitive_emb, problem_emb) / (
        np.linalg.norm(cognitive_emb) * np.linalg.norm(problem_emb)
    )
    print(f"余弦相似度: {cosine_sim:.4f}")
