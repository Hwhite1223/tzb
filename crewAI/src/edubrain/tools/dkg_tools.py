#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DKG Tools - 动态知识图谱只读查询工具
基于 DKG API 使用指南实现
"""

import os
import requests
import time
import logging
from typing import Dict, Optional, List, Any
from functools import wraps
import json
from crewai.tools import tool
from crewAI.src.edubrain.mappings.skill_mappings import get_skill_id

from .id_mapping import normalize_student_id_for_dkg

logger = logging.getLogger(__name__)


class DKGClient:
    """DKG API 客户端（只读）"""
    
    def __init__(self, base_url: Optional[str] = None, timeout: int = 30, max_retries: int = 3):
        """
        初始化DKG客户端
        
        Args:
            base_url: DKG API 基地址，默认从环境变量获取
            timeout: 请求超时时间
            max_retries: 最大重试次数
        """
        self.base_url = base_url or os.getenv("DKG_API_BASE_URL", "http://127.0.0.1:5000")
        self.timeout = timeout
        self.max_retries = max_retries
        
        # 确保base_url不以/结尾
        self.base_url = self.base_url.rstrip('/')
        
        logger.info(f"DKG客户端初始化: {self.base_url}, 超时={timeout}s, 重试={max_retries}")
    
    def _retry_request(self, method: str, url: str, **kwargs) -> requests.Response:
        """
        带重试的请求
        
        Args:
            method: HTTP方法
            url: 请求URL
            **kwargs: requests参数
            
        Returns:
            响应对象
        """
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                response = requests.request(
                    method=method,
                    url=url,
                    timeout=self.timeout,
                    **kwargs
                )
                
                # 将所有2xx视为成功 (如 POST 返回201 Created)
                if 200 <= response.status_code < 300:
                    return response
                elif response.status_code in [500, 502, 503, 504]:
                    # 服务器错误，可重试
                    logger.warning(f"DKG服务器错误 {response.status_code}，尝试 {attempt + 1}/{self.max_retries + 1}")
                    if attempt < self.max_retries:
                        time.sleep(2 ** attempt)  # 指数退避
                        continue
                else:
                    # 客户端错误，不重试
                    logger.error(f"DKG客户端错误: {response.status_code} - {response.text}")
                    response.raise_for_status()
                    
            except requests.exceptions.RequestException as e:
                last_exception = e
                logger.warning(f"DKG请求异常: {e}，尝试 {attempt + 1}/{self.max_retries + 1}")
                if attempt < self.max_retries:
                    time.sleep(2 ** attempt)
                    continue
        
        # 所有重试都失败
        raise last_exception or Exception("DKG请求失败")
    
    def get_status(self) -> Dict:
        """检查DKG服务状态"""
        try:
            url = f"{self.base_url}/api/status"
            response = self._retry_request("GET", url)
            return response.json()
        except Exception as e:
            logger.error(f"获取DKG状态失败: {e}")
            return {"error": str(e), "status": "unavailable"}
    
    def get_student_profile(self, student_id: str) -> Dict:
        """
        获取学生档案
        
        Args:
            student_id: 学生ID（支持序号或真实ID，自动转换）
            
        Returns:
            学生档案信息
        """
        # 转换为DKG查询需要的真实用户ID
        real_user_id = normalize_student_id_for_dkg(student_id)
        logger.info(f"学生ID转换: {student_id} -> {real_user_id} (用于DKG查询)")
        
        try:
            url = f"{self.base_url}/api/student/{real_user_id}/profile"
            response = self._retry_request("GET", url)
            return response.json()
        except Exception as e:
            logger.error(f"获取学生档案失败 (原始ID: {student_id}, 查询ID: {real_user_id}): {e}")
            return {
                "error": str(e),
                "student_id": student_id,
                "real_user_id": real_user_id,
                "fallback": True
            }
    
    def get_problem_details(self, problem_id: int) -> Dict:
        """
        获取题目详情
        
        Args:
            problem_id: 题目ID
            
        Returns:
            题目详情
        """
        try:
            url = f"{self.base_url}/api/problem/{problem_id}/details"
            response = self._retry_request("GET", url)
            return response.json()
        except Exception as e:
            logger.error(f"获取题目详情失败 (ID: {problem_id}): {e}")
            return {
                "error": str(e),
                "problem_id": problem_id,
                "fallback": True
            }
    
    def get_similar_problems(self, problem_id: int, top_n: int = 5) -> Dict:
        """
        获取相似题目
        
        Args:
            problem_id: 题目ID
            top_n: 返回相似题目数量
            
        Returns:
            相似题目列表
        """
        try:
            url = f"{self.base_url}/api/problem/{problem_id}/similar"
            params = {"top_n": top_n}
            response = self._retry_request("GET", url, params=params)
            return {"similar_problems": response.json()}
        except Exception as e:
            logger.error(f"获取相似题目失败 (ID: {problem_id}): {e}")
            return {
                "error": str(e),
                "problem_id": problem_id,
                "similar_problems": []
            }
    
    def get_skill_details(self, skill_id: int) -> Dict:
        """
        获取技能详情
        
        Args:
            skill_id: 技能ID
            
        Returns:
            技能详情
        """
        try:
            url = f"{self.base_url}/api/skill/{skill_id}/details"
            response = self._retry_request("GET", url)
            return response.json()
        except Exception as e:
            logger.error(f"获取技能详情失败 (ID: {skill_id}): {e}")
            return {
                "error": str(e),
                "skill_id": skill_id,
                "fallback": True
            }
    
    def get_similar_skills(self, skill_id: int, top_n: int = 5) -> Dict:
        """
        获取相似技能
        
        Args:
            skill_id: 技能ID
            top_n: 返回相似技能数量
            
        Returns:
            相似技能列表
        """
        try:
            url = f"{self.base_url}/api/skill/{skill_id}/similar"
            params = {"top_n": top_n}
            response = self._retry_request("GET", url, params=params)
            return {"similar_skills": response.json()}
        except Exception as e:
            logger.error(f"获取相似技能失败 (ID: {skill_id}): {e}")
            return {
                "error": str(e),
                "skill_id": skill_id,
                "similar_skills": []
            }

    def record_interaction(self, student_id: int, problem_id: int, correct: int) -> Dict:
        """
        记录一次学习交互

        Args:
            student_id: 学生真实用户ID
            problem_id: 题目ID
            correct: 是否作答正确，1正确/0错误

        Returns:
            记录结果
        """
        try:
            url = f"{self.base_url}/api/interaction"
            payload = {
                "student_id": student_id,
                "problem_id": problem_id,
                "correct": int(correct),
            }
            headers = {"Content-Type": "application/json"}
            response = self._retry_request("POST", url, json=payload, headers=headers)
            # 有些实现返回201，统一转为dict
            try:
                return response.json()
            except Exception:
                return {"status": response.status_code}
        except Exception as e:
            logger.error(f"记录交互失败 (student={student_id}, problem={problem_id}): {e}")
            return {"error": str(e)}


# 全局客户端实例
_global_client: Optional[DKGClient] = None


def get_global_client() -> DKGClient:
    """获取全局DKG客户端"""
    global _global_client
    if _global_client is None:
        _global_client = DKGClient()
    return _global_client


def init_global_client(base_url: str, timeout: int = 30, max_retries: int = 3):
    """初始化全局DKG客户端"""
    global _global_client
    _global_client = DKGClient(base_url, timeout, max_retries)


# CrewAI 工具函数
@tool
def get_student_profile(student_id: int) -> str:
    """
    获取学生档案（CrewAI工具函数）
    
    Args:
        student_id: 学生ID
        
    Returns:
        JSON格式的学生档案字符串
    """
    try:
        client = get_global_client()
        profile = client.get_student_profile(student_id)
        return json.dumps(profile, ensure_ascii=False, indent=2)
    except Exception as e:
        error_result = {
            "error": str(e),
            "student_id": student_id,
            "message": "DKG服务不可用，使用回退策略"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_problem_details(problem_id: int) -> str:
    """
    获取题目详情（CrewAI工具函数）
    
    Args:
        problem_id: 题目ID
        
    Returns:
        JSON格式的题目详情字符串
    """
    try:
        client = get_global_client()
        details = client.get_problem_details(problem_id)
        return json.dumps(details, ensure_ascii=False, indent=2)
    except Exception as e:
        error_result = {
            "error": str(e),
            "problem_id": problem_id,
            "message": "DKG服务不可用，使用回退策略"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_similar_problems(problem_id: int, top_n: int = 5) -> str:
    """
    获取相似题目（CrewAI工具函数）
    
    Args:
        problem_id: 题目ID
        top_n: 返回数量
        
    Returns:
        JSON格式的相似题目列表字符串
    """
    try:
        client = get_global_client()
        similar = client.get_similar_problems(problem_id, top_n)
        return json.dumps(similar, ensure_ascii=False, indent=2)
    except Exception as e:
        error_result = {
            "error": str(e),
            "problem_id": problem_id,
            "similar_problems": [],
            "message": "DKG服务不可用"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_skill_details(skill_id: int) -> str:
    """
    获取技能详情（CrewAI工具函数）
    
    Args:
        skill_id: 技能ID
        
    Returns:
        JSON格式的技能详情字符串
    """
    try:
        client = get_global_client()
        details = client.get_skill_details(skill_id)
        return json.dumps(details, ensure_ascii=False, indent=2)
    except Exception as e:
        error_result = {
            "error": str(e),
            "skill_id": skill_id,
            "message": "DKG服务不可用"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_skill_by_name(skill_name: str) -> str:
    """
    根据技能名称获取技能信息（CrewAI工具函数）
    严格要求：通过本地映射先获取技能ID，再调用DKG查询真实数据，不允许返回模拟数据。
    
    Args:
        skill_name: 技能名称（如"Estimation"）
        
    Returns:
        JSON格式的技能信息字符串
    """
    try:
        client = get_global_client()
        # 1) 通过映射获取技能ID
        skill_id = get_skill_id(skill_name)
        if skill_id == -1:
            return json.dumps({
                "error": "skill_not_found_in_mapping",
                "skill_name": skill_name,
                "message": "未在本地映射中找到该技能名称，请检查拼写或更新映射表"
            }, ensure_ascii=False, indent=2)
        
        # 2) 查询DKG获取技能详情
        details = client.get_skill_details(skill_id)
        result = {
            "skill_name": skill_name,
            "skill_id": skill_id,
            "details": details
        }
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({
            "error": str(e),
            "skill_name": skill_name,
            "message": "根据名称查询技能失败"
        }, ensure_ascii=False, indent=2)

@tool
def record_interaction(student_id: str, problem_id: int, correct: int) -> str:
    """
    记录一次学习交互（CrewAI工具函数）

    注意：student_id 可以是序号或真实ID，这里会自动转换为真实用户ID再写入DKG。
    """
    try:
        client = get_global_client()
        real_user_id = normalize_student_id_for_dkg(str(student_id))
        result = client.record_interaction(int(real_user_id), int(problem_id), int(correct))
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({
            "error": str(e),
            "student_id": student_id,
            "problem_id": problem_id
        }, ensure_ascii=False, indent=2)

@tool
def get_similar_skills_by_id(skill_id: int, top_n: int = 5) -> str:
    """
    通过技能ID查询相似技能（CrewAI工具函数）
    
    Args:
        skill_id: 技能ID
        top_n: 返回数量
    Returns:
        JSON字符串，包含similar_skills列表
    """
    try:
        client = get_global_client()
        data = client.get_similar_skills(skill_id, top_n)
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({
            "error": str(e),
            "skill_id": skill_id,
            "similar_skills": []
        }, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    
    client = DKGClient()
    
    print("🔍 测试DKG连接...")
    status = client.get_status()
    print(f"状态: {json.dumps(status, ensure_ascii=False, indent=2)}")
    
    if "error" not in status:
        print("\n🔍 测试学生档案查询...")
        profile = client.get_student_profile(79021)
        print(f"学生档案: {json.dumps(profile, ensure_ascii=False, indent=2)}")
        
        print("\n🔍 测试题目详情查询...")
        problem = client.get_problem_details(54023)
        print(f"题目详情: {json.dumps(problem, ensure_ascii=False, indent=2)}")
        
        print("\n🔍 测试相似题目查询...")
        similar = client.get_similar_problems(54023, 3)
        print(f"相似题目: {json.dumps(similar, ensure_ascii=False, indent=2)}")
    else:
        print("❌ DKG服务不可用，跳过详细测试")