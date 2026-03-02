#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技能查询工具 - 支持按名称查询技能ID，然后调用DKG获取详细信息
"""

import os
import json
import logging
from typing import Dict, Optional, List, Any
from crewai.tools import tool

from .dkg_tools import get_global_client

logger = logging.getLogger(__name__)


class SkillMapper:
    """技能名称到ID的映射管理器"""
    
    def __init__(self):
        # 技能名称到ID的映射表
        # 在实际项目中，这应该从数据库或配置文件加载
        self.skill_name_to_id = {
            # 数学基础技能
            "Estimation": 1001,
            "Numerical Reasoning": 1002,
            "Algebraic Simplification": 1003,
            "Function Domain Analysis": 1004,
            "Probability": 1005,
            "Geometry Rotation": 1006,
            "Spatial Reasoning": 1007,
            "Volume Calculation": 1008,
            
            # 中文技能名称
            "估算": 1001,
            "数值推理": 1002,
            "代数简化": 1003,
            "函数定义域分析": 1004,
            "概率": 1005,
            "几何旋转": 1006,
            "空间推理": 1007,
            "体积计算": 1008,
            
            # 扩展技能
            "Fraction Operations": 1009,
            "Graph Reading": 1010,
            "Pattern Recognition": 1011,
            "Logical Reasoning": 1012,
            "Data Analysis": 1013,
            "Statistical Inference": 1014,
            "Coordinate Geometry": 1015,
            "Trigonometry": 1016,
            
            # 高级技能
            "Abstract Thinking": 2001,
            "Problem Decomposition": 2002,
            "Cross-Domain Transfer": 2003,
            "Metacognitive Awareness": 2004,
            "Error Detection": 2005,
            "Strategy Selection": 2006,
        }
        
        # 反向映射：ID到名称
        self.skill_id_to_name = {v: k for k, v in self.skill_name_to_id.items()}
        
        # 技能详细信息缓存
        self.skill_details_cache = {}
        
        logger.info(f"技能映射器初始化完成，支持 {len(self.skill_name_to_id)} 个技能")
    
    def get_skill_id(self, skill_name: str) -> Optional[int]:
        """
        根据技能名称获取ID
        
        Args:
            skill_name: 技能名称
            
        Returns:
            技能ID，如果未找到返回None
        """
        # 精确匹配
        if skill_name in self.skill_name_to_id:
            return self.skill_name_to_id[skill_name]
        
        # 忽略大小写匹配
        skill_name_lower = skill_name.lower()
        for name, skill_id in self.skill_name_to_id.items():
            if name.lower() == skill_name_lower:
                return skill_id
        
        # 模糊匹配
        for name, skill_id in self.skill_name_to_id.items():
            if skill_name.lower() in name.lower() or name.lower() in skill_name.lower():
                logger.info(f"模糊匹配技能: '{skill_name}' -> '{name}' (ID: {skill_id})")
                return skill_id
        
        logger.warning(f"未找到技能: {skill_name}")
        return None
    
    def get_skill_name(self, skill_id: int) -> Optional[str]:
        """
        根据技能ID获取名称
        
        Args:
            skill_id: 技能ID
            
        Returns:
            技能名称，如果未找到返回None
        """
        return self.skill_id_to_name.get(skill_id)
    
    def search_skills(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        搜索技能
        
        Args:
            query: 搜索关键词
            max_results: 最大返回结果数
            
        Returns:
            匹配的技能列表
        """
        results = []
        query_lower = query.lower()
        
        for name, skill_id in self.skill_name_to_id.items():
            if query_lower in name.lower():
                results.append({
                    "skill_id": skill_id,
                    "skill_name": name,
                    "match_type": "exact" if query_lower == name.lower() else "partial"
                })
        
        # 按匹配类型排序：精确匹配优先
        results.sort(key=lambda x: (x["match_type"] == "partial", x["skill_name"]))
        
        return results[:max_results]
    
    def get_skill_details_from_dkg(self, skill_id: int) -> Dict[str, Any]:
        """
        从DKG获取技能详细信息
        
        Args:
            skill_id: 技能ID
            
        Returns:
            技能详细信息
        """
        # 检查缓存
        if skill_id in self.skill_details_cache:
            return self.skill_details_cache[skill_id]
        
        try:
            # 调用DKG获取详情
            dkg_client = get_global_client()
            details = dkg_client.get_skill_details(skill_id)
            
            # 添加本地信息
            skill_name = self.get_skill_name(skill_id)
            if skill_name:
                details["local_name"] = skill_name
            
            # 缓存结果
            self.skill_details_cache[skill_id] = details
            
            return details
            
        except Exception as e:
            logger.error(f"从DKG获取技能详情失败 (ID: {skill_id}): {e}")
            
            # 返回基础信息
            fallback_info = {
                "skill_id": skill_id,
                "skill_name": self.get_skill_name(skill_id) or f"Skill_{skill_id}",
                "error": str(e),
                "fallback": True,
                "description": "技能详细信息暂时不可用"
            }
            
            return fallback_info


# 全局技能映射器
_skill_mapper: Optional[SkillMapper] = None


def get_skill_mapper() -> SkillMapper:
    """获取全局技能映射器"""
    global _skill_mapper
    if _skill_mapper is None:
        _skill_mapper = SkillMapper()
    return _skill_mapper


@tool
def search_skill_by_name(skill_name: str) -> str:
    """
    根据技能名称搜索技能信息
    
    Args:
        skill_name: 技能名称（支持中英文、模糊匹配）
        
    Returns:
        JSON格式的技能搜索结果
    """
    try:
        mapper = get_skill_mapper()
        
        # 首先尝试精确查找
        skill_id = mapper.get_skill_id(skill_name)
        
        if skill_id:
            # 找到精确匹配，获取详细信息
            details = mapper.get_skill_details_from_dkg(skill_id)
            
            result = {
                "search_query": skill_name,
                "search_type": "exact_match",
                "skill_found": True,
                "skill_id": skill_id,
                "skill_name": mapper.get_skill_name(skill_id),
                "skill_details": details
            }
        else:
            # 没有精确匹配，尝试模糊搜索
            search_results = mapper.search_skills(skill_name, max_results=5)
            
            result = {
                "search_query": skill_name,
                "search_type": "fuzzy_search",
                "skill_found": len(search_results) > 0,
                "possible_matches": search_results,
                "suggestion": "请从可能匹配项中选择正确的技能"
            }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "search_query": skill_name,
            "error": str(e),
            "skill_found": False,
            "message": "技能搜索失败"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_skill_details_by_id(skill_id: int) -> str:
    """
    根据技能ID获取详细信息
    
    Args:
        skill_id: 技能ID
        
    Returns:
        JSON格式的技能详细信息
    """
    try:
        mapper = get_skill_mapper()
        details = mapper.get_skill_details_from_dkg(skill_id)
        
        result = {
            "skill_id": skill_id,
            "query_type": "by_id",
            "skill_details": details
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "skill_id": skill_id,
            "error": str(e),
            "message": "获取技能详情失败"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_similar_skills_by_name(skill_name: str, top_n: int = 5) -> str:
    """
    根据技能名称获取相似技能
    
    Args:
        skill_name: 技能名称
        top_n: 返回相似技能数量
        
    Returns:
        JSON格式的相似技能列表
    """
    try:
        mapper = get_skill_mapper()
        
        # 先获取技能ID
        skill_id = mapper.get_skill_id(skill_name)
        
        if not skill_id:
            return json.dumps({
                "skill_name": skill_name,
                "error": "技能未找到",
                "similar_skills": []
            }, ensure_ascii=False, indent=2)
        
        # 调用DKG获取相似技能
        dkg_client = get_global_client()
        similar_result = dkg_client.get_similar_skills(skill_id, top_n)
        
        # 为相似技能添加名称信息
        if "similar_skills" in similar_result:
            for skill in similar_result["similar_skills"]:
                if "skill_id" in skill:
                    local_name = mapper.get_skill_name(skill["skill_id"])
                    if local_name:
                        skill["local_name"] = local_name
        
        result = {
            "query_skill_name": skill_name,
            "query_skill_id": skill_id,
            "similar_skills_count": len(similar_result.get("similar_skills", [])),
            "similar_skills": similar_result
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "skill_name": skill_name,
            "error": str(e),
            "similar_skills": []
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def batch_query_skills(skill_names: str) -> str:
    """
    批量查询多个技能信息
    
    Args:
        skill_names: JSON格式的技能名称列表字符串
        
    Returns:
        JSON格式的批量查询结果
    """
    try:
        # 解析技能名称列表
        if isinstance(skill_names, str):
            names_list = json.loads(skill_names)
        else:
            names_list = skill_names
        
        mapper = get_skill_mapper()
        results = []
        
        for skill_name in names_list:
            try:
                skill_id = mapper.get_skill_id(skill_name)
                
                if skill_id:
                    details = mapper.get_skill_details_from_dkg(skill_id)
                    results.append({
                        "skill_name": skill_name,
                        "skill_id": skill_id,
                        "found": True,
                        "details": details
                    })
                else:
                    # 尝试模糊搜索
                    search_results = mapper.search_skills(skill_name, max_results=3)
                    results.append({
                        "skill_name": skill_name,
                        "found": False,
                        "possible_matches": search_results
                    })
                    
            except Exception as e:
                results.append({
                    "skill_name": skill_name,
                    "found": False,
                    "error": str(e)
                })
        
        summary = {
            "total_queried": len(names_list),
            "found_count": sum(1 for r in results if r.get("found", False)),
            "not_found_count": sum(1 for r in results if not r.get("found", False)),
            "results": results
        }
        
        return json.dumps(summary, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "message": "批量查询失败"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    
    mapper = SkillMapper()
    
    print("🔍 测试技能查询...")
    
    # 测试精确匹配
    test_skills = ["Estimation", "概率", "Spatial Reasoning"]
    
    for skill_name in test_skills:
        print(f"\n查询技能: {skill_name}")
        skill_id = mapper.get_skill_id(skill_name)
        if skill_id:
            print(f"  技能ID: {skill_id}")
            details = mapper.get_skill_details_from_dkg(skill_id)
            print(f"  详情: {details.get('skill_name', '未知')}")
        else:
            print(f"  未找到，尝试搜索...")
            search_results = mapper.search_skills(skill_name)
            for result in search_results:
                print(f"    候选: {result['skill_name']} (ID: {result['skill_id']})")
    
    # 测试模糊搜索
    print(f"\n🔍 模糊搜索 'geo':")
    search_results = mapper.search_skills('geo')
    for result in search_results:
        print(f"  {result['skill_name']} (ID: {result['skill_id']}, 匹配: {result['match_type']})")
