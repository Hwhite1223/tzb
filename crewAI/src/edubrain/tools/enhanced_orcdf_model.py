#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版ORCDF诊断工具 - 结合embedding信息
使用真实的diagnosis_provider从pkl文件获取诊断结果
"""

import json
import logging
from typing import Dict, Any, Optional
from crewai.tools import tool

# 导入真实的诊断提供器
from .diagnosis_provider import get_student_mastery as _get_student_mastery
from .integrated_tools import collect_dkg_data, generate_educational_descriptions, process_semantic_embeddings

logger = logging.getLogger(__name__)


def _get_embedding_data_internal(student_id: str, problem_id: str) -> Dict[str, Any]:
    """内部获取embedding数据"""
    try:
        # 执行三步流程获取embedding数据
        logger.info("内部执行DKG数据收集...")
        dkg_result = collect_dkg_data._run(student_id, problem_id)
        
        logger.info("内部执行教育描述生成...")
        desc_result = generate_educational_descriptions._run(dkg_result)
        
        logger.info("内部执行语义嵌入处理...")
        embed_result = process_semantic_embeddings._run(desc_result)
        
        return json.loads(embed_result)
    except Exception as e:
        logger.error(f"内部获取embedding数据失败: {e}")
        return {"status": "error", "error": str(e)}


@tool
def run_enhanced_orcdf_diagnosis(student_id: str, problem_id: str, embedding_data_json: Optional[str] = None, additional_info: Optional[str] = None) -> str:
    """
    增强版ORCDF认知诊断工具 - 自动获取或使用提供的embedding信息
    
    Args:
        student_id: Student ID
        problem_id: Problem ID  
        embedding_data_json: Optional embedding data, if empty will be automatically retrieved internally
        additional_info: Additional information (such as answer correctness)
        
    Returns:
        Enhanced diagnosis results in JSON format, including ORCDF predictions and embedding analysis
    """
    try:
        result = {
            "diagnosis_type": "Enhanced_ORCDF",
            "student_id": student_id,
            "problem_id": problem_id,
            "embedding_enhanced": True
        }
        
        # 1. Use real ORCDF diagnosis provider to get student mastery
        logger.info(f"Getting real ORCDF diagnosis results for student {student_id}...")
        orcdf_result = _get_student_mastery._run(student_id)
        result["orcdf_diagnosis"] = orcdf_result
        
        # 2. Get embedding data
        embedding_data = None
        if embedding_data_json and str(embedding_data_json).strip() and str(embedding_data_json).strip() != "{}" and str(embedding_data_json).lower() != "null":
            # Use provided embedding data
            try:
                embedding_data = json.loads(str(embedding_data_json))
                logger.info("Using provided embedding data")
            except Exception as e:
                logger.warning(f"Failed to parse provided embedding data: {e}")
                
        if not embedding_data or embedding_data.get("status") != "success":
            # Automatically retrieve embedding data internally
            logger.info("Automatically retrieving embedding data internally...")
            embedding_data = _get_embedding_data_internal(student_id, problem_id)
        
        # 3. Parse embedding data for analysis
        if embedding_data and embedding_data.get("status") == "success":
            result["embedding_analysis"] = {
                "embeddings_available": True,
                "similarities": embedding_data.get("similarities", {}),
                "embedding_quality": "good" if embedding_data.get("embeddings", {}) else "limited"
            }
            
            # 4. Enhance diagnosis by combining embedding information
            similarities = embedding_data.get("similarities", {})
            if similarities and "overall_mastery" in orcdf_result:
                # Adjust overall mastery confidence based on similarity
                original_mastery = orcdf_result["overall_mastery"]
                student_problem_sim = similarities.get("student_problem", 0)
                
                # Increase confidence when similarity is high, decrease when low
                # Use more conservative adjustment strategy since original_mastery is already a probability
                enhancement_factor = (student_problem_sim - 0.5) * 0.1  # Reduce adjustment magnitude
                enhanced_mastery = max(0.0, min(1.0, original_mastery + enhancement_factor))
                
                result["enhanced_prediction"] = {
                    "original_mastery": original_mastery,
                    "embedding_similarity": student_problem_sim,
                    "enhanced_mastery": enhanced_mastery,
                    "enhancement_factor": enhancement_factor,
                    "explanation": f"基于学生-题目语义相似度({student_problem_sim:.3f})调整掌握度预测"
                }
            else:
                result["enhanced_prediction"] = {
                    "status": "no_similarity_data",
                    "fallback": "使用原始ORCDF结果"
                }
        else:
            result["embedding_analysis"] = {
                "embeddings_available": False,
                "error": embedding_data.get("error", "Unknown embedding error") if embedding_data else "No embedding data",
                "fallback": "使用原始ORCDF结果"
            }
        
        # 5. Generate comprehensive analysis
        result["comprehensive_analysis"] = generate_comprehensive_analysis(result)
        result["status"] = "success"
        result["timestamp"] = orcdf_result.get("timestamp")
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "diagnosis_type": "Enhanced_ORCDF",
            "student_id": student_id,
            "problem_id": problem_id,
            "status": "error",
            "error": str(e),
            "message": "Enhanced ORCDF diagnosis failed"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


def generate_comprehensive_analysis(diagnosis_result: Dict[str, Any]) -> Dict[str, Any]:
    """Generate comprehensive analysis results based on real ORCDF data"""
    
    orcdf_data = diagnosis_result.get("orcdf_diagnosis", {})
    embedding_data = diagnosis_result.get("embedding_analysis", {})
    enhanced_pred = diagnosis_result.get("enhanced_prediction", {})
    
    analysis = {
        "integration_status": "success" if embedding_data.get("embeddings_available") else "orcdf_only",
        "reliability_score": 0.0,
        "key_insights": [],
        "methodology": [],
        "student_performance": {}
    }
    
    # 从真实ORCDF数据提取信息
    if "overall_mastery" in orcdf_data:
        overall_mastery = orcdf_data["overall_mastery"]
        weak_skills = orcdf_data.get("weak_skills", {})
        strong_skills = orcdf_data.get("strong_skills", {})
        
        # 学生整体表现分析
        analysis["student_performance"] = {
            "overall_mastery": overall_mastery,
            "weak_skills_count": len(weak_skills.get("indices", [])),
            "strong_skills_count": len(strong_skills.get("indices", [])),
            "performance_level": "高水平" if overall_mastery > 0.7 else "中等水平" if overall_mastery > 0.4 else "需要提升"
        }
        
        # 生成关键洞察
        analysis["key_insights"].append(f"学生整体掌握度: {overall_mastery:.3f}")
        
        if weak_skills.get("indices"):
            weak_indices = weak_skills["indices"][:3]  # 取前3个最薄弱的
            analysis["key_insights"].append(f"最薄弱知识点: {weak_indices}")
            
        if strong_skills.get("indices"):
            strong_indices = strong_skills["indices"][:3]  # 取前3个最强的
            analysis["key_insights"].append(f"最强知识点: {strong_indices}")
    
    # 计算可靠性评分
    if enhanced_pred.get("enhanced_mastery") is not None:
        analysis["reliability_score"] = 0.85 + abs(enhanced_pred.get("enhancement_factor", 0)) * 0.1
        analysis["methodology"].append("真实ORCDF + Embedding增强")
        analysis["key_insights"].append(f"语义相似度增强: {enhanced_pred.get('enhancement_factor', 0):.3f}")
    else:
        # 使用真实ORCDF数据的可靠性
        analysis["reliability_score"] = 0.9  # 真实模型数据具有较高可靠性
        analysis["methodology"].append("真实ORCDF诊断模型")
        analysis["key_insights"].append("基于训练完成的ORCDF模型预测")
    
    # 诊断建议
    if "overall_mastery" in orcdf_data:
        mastery = orcdf_data["overall_mastery"]
        if mastery < 0.3:
            analysis["key_insights"].append("建议：重点补强基础知识")
        elif mastery > 0.7:
            analysis["key_insights"].append("建议：可以挑战更高难度内容")
        else:
            analysis["key_insights"].append("建议：针对薄弱知识点进行专项练习")
    
    return analysis
