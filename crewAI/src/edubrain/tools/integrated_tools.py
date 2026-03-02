#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integrated Tools - Providing clear three-step workflow for agents
1. AutoGen Education Analysis Team - Multi-expert collaboration for educational information analysis
2. Embedding Processing Tool - Generate embeddings and similarities based on descriptions
"""

import json
import os
import logging
from typing import Dict, Any, Optional
from crewai.tools import tool

# 导入AutoGen教育分析工具
try:
    from .autogen_education_analysis import call_autogen_education_analysis_team as _call_autogen_team
except ImportError:
    print("警告: 无法导入AutoGen教育分析工具")
    _call_autogen_team = None

# 导入底层工具
try:
    from .dkg_tools import (
        get_student_profile as _get_student_profile,
        get_problem_details as _get_problem_details, 
        get_similar_problems as _get_similar_problems,
        get_skill_details as _get_skill_details,
        get_skill_by_name as _get_skill_by_name,
        get_similar_skills_by_id as _get_similar_skills_by_id
    )
    from .description_tools import (
        build_student_prompt as _build_student_prompt,
        build_problem_prompt as _build_problem_prompt,
        build_skill_prompt as _build_skill_prompt,
        generate_student_description as _generate_student_description,
        generate_problem_description as _generate_problem_description,
        generate_skill_description as _generate_skill_description
    )
    from .embedding_tools import (
        get_student_cognitive_embedding as _get_student_cognitive_embedding,
        get_problem_embedding as _get_problem_embedding,
        compute_embedding_similarity as _compute_embedding_similarity
    )
except ImportError:
    # 如果相对导入失败，尝试绝对导入
    import sys
    import os
    
    # 添加项目根目录到路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_dir))))
    sys.path.insert(0, project_root)
    sys.path.insert(0, os.path.join(project_root, 'crewAI', 'src'))
    
    from edubrain.tools.dkg_tools import (
        get_student_profile as _get_student_profile,
        get_problem_details as _get_problem_details, 
        get_similar_problems as _get_similar_problems,
        get_skill_details as _get_skill_details,
        get_skill_by_name as _get_skill_by_name,
        get_similar_skills_by_id as _get_similar_skills_by_id
    )
    from edubrain.tools.description_tools import (
        build_student_prompt as _build_student_prompt,
        build_problem_prompt as _build_problem_prompt,
        build_skill_prompt as _build_skill_prompt,
        generate_student_description as _generate_student_description,
        generate_problem_description as _generate_problem_description,
        generate_skill_description as _generate_skill_description
    )
    from edubrain.tools.embedding_tools import (
        get_student_cognitive_embedding as _get_student_cognitive_embedding,
        get_problem_embedding as _get_problem_embedding,
        compute_embedding_similarity as _compute_embedding_similarity
    )

logger = logging.getLogger(__name__)


@tool
def collect_dkg_data(student_id: str, problem_id: str) -> str:
    """
    DKG Data Collection Tool - Comprehensive retrieval of student, problem, and skill information (basic data only)
    
    Args:
        student_id: Student ID
        problem_id: Problem ID
        
    Returns:
        Complete DKG data in JSON format, including student profile, problem details, similar problems, skill information, etc.
    """
    try:
        result = {
            "collection_type": "complete_dkg_data_basic",
            "student_id": student_id,
            "problem_id": problem_id,
            "data": {}
        }
        
        # 1. 获取学生档案
        logger.info(f"获取学生 {student_id} 档案...")
        student_profile_json = _get_student_profile._run(int(student_id))
        student_profile = json.loads(student_profile_json)
        result["data"]["student_profile"] = student_profile
        
        # 2. Get problem details
        logger.info(f"Getting problem {problem_id} details...")
        problem_details_json = _get_problem_details._run(int(problem_id))
        problem_details = json.loads(problem_details_json)
        result["data"]["problem_details"] = problem_details
        
        # 3. Basic data collection only - no multimodal analysis
        logger.info(f"Collecting basic problem data only (no image analysis)")
        result["data"]["image_analysis"] = {
            "has_image": False,
            "message": f"Image analysis moved to Learning Path Planning Agent"
        }
        
        # 4. 获取相似题目
        logger.info(f"获取题目 {problem_id} 的相似题目...")
        similar_problems_json = _get_similar_problems._run(int(problem_id), 5)
        similar_problems = json.loads(similar_problems_json)
        result["data"]["similar_problems"] = similar_problems
        
        # 5. 获取技能信息
        required_skills = problem_details.get("required_skills", [])
        if required_skills:
            target_skill = required_skills[0]  # 取第一个技能作为主要技能
            logger.info(f"获取技能 {target_skill} 信息...")
            
            # 通过技能名称获取技能详情
            skill_info_json = _get_skill_by_name._run(target_skill)
            skill_info = json.loads(skill_info_json)
            result["data"]["skill_info"] = skill_info
            
            # 如果成功获取技能ID，再获取相似技能
            if "skill_id" in skill_info:
                skill_id = skill_info["skill_id"]
                logger.info(f"获取技能 {skill_id} 的相似技能...")
                similar_skills_json = _get_similar_skills_by_id._run(int(skill_id), 5)
                similar_skills = json.loads(similar_skills_json)
                result["data"]["similar_skills"] = similar_skills
            else:
                result["data"]["similar_skills"] = {"similar_skills": []}
        else:
            # 如果没有指定技能，使用默认技能
            result["data"]["skill_info"] = {"skill_name": "General", "skill_id": 1}
            result["data"]["similar_skills"] = {"similar_skills": []}
        
        result["status"] = "success"
        result["message"] = "Basic DKG data collection completed (image analysis excluded)"
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "collection_type": "complete_dkg_data_basic",
            "student_id": student_id,
            "problem_id": problem_id,
            "status": "error",
            "error": str(e),
            "message": "Basic DKG data collection failed"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def generate_educational_descriptions(dkg_data_json: str) -> str:
    """
    Educational Description Generation Tool - Generate prompts and descriptions for students, problems, and skills based on DKG data
    
    Args:
        dkg_data_json: JSON data from collect_dkg_data tool
        
    Returns:
        Prompts and descriptions data in JSON format
    """
    try:
        # 解析输入数据 - 支持字典或JSON字符串（采用参考文件的简单方法）
        if isinstance(dkg_data_json, dict):
            dkg_data = dkg_data_json
        elif isinstance(dkg_data_json, str):
            if dkg_data_json.strip():
                dkg_data = json.loads(dkg_data_json)
            else:
                raise ValueError("Empty JSON string input")
        else:
            raise ValueError(f"Unsupported input type: {type(dkg_data_json)}")
            
        # Validate parsing result
        if not isinstance(dkg_data, dict):
            raise ValueError(f"Parsing result is not dictionary type: {type(dkg_data)}")
            
        logger.info(f"Successfully parsed DKG data, contains keys: {list(dkg_data.keys())}")
        if dkg_data.get("status") != "success":
            raise ValueError("Input DKG data is invalid or collection failed")
        
        data = dkg_data.get("data", {})
        student_profile = data.get("student_profile", {})
        problem_details = data.get("problem_details", {})
        skill_info = data.get("skill_info", {})
        
        result = {
            "generation_type": "educational_descriptions",
            "student_id": dkg_data.get("student_id"),
            "problem_id": dkg_data.get("problem_id"),
            "prompts": {},
            "descriptions": {},
            "status": "success"
        }
        
        # 1. Generate prompts
        logger.info("Generating student prompt...")
        student_prompt = _build_student_prompt._run(json.dumps(student_profile, ensure_ascii=False))
        result["prompts"]["student"] = student_prompt
        
        logger.info("Generating problem prompt...")
        problem_prompt = _build_problem_prompt._run(json.dumps(problem_details, ensure_ascii=False))
        result["prompts"]["problem"] = problem_prompt
        
        logger.info("Generating skill prompt...")
        skill_prompt = _build_skill_prompt._run(json.dumps(skill_info, ensure_ascii=False))
        result["prompts"]["skill"] = skill_prompt
        
        # 2. Generate descriptions
        logger.info("Generating student description...")
        student_description = _generate_student_description._run(student_prompt)
        result["descriptions"]["student"] = student_description
        
        logger.info("Generating problem description...")
        problem_description = _generate_problem_description._run(problem_prompt)
        result["descriptions"]["problem"] = problem_description
        
        logger.info("Generating skill description...")
        skill_description = _generate_skill_description._run(skill_prompt)
        result["descriptions"]["skill"] = skill_description
        
        result["message"] = "Educational description generation completed"
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "generation_type": "educational_descriptions",
            "status": "error",
            "error": str(e),
            "message": "Description generation failed"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)



@tool
def process_semantic_embeddings_robust(student_id: str = "", problem_id: str = "", descriptions_json: Optional[str] = None) -> str:
    """
    Enhanced Embedding Processing Tool - Supports direct data retrieval from student ID and problem ID
    
    Args:
        student_id: Student ID
        problem_id: Problem ID  
        descriptions_json: Optional descriptions data, if empty will be generated internally
        
    Returns:
        Embeddings and similarity data in JSON format
    """
    try:
        descriptions_data = None
        
        # 添加详细的调试信息
        logger.info(f"Received descriptions_json type: {type(descriptions_json)}")
        logger.info(f"Descriptions_json is None: {descriptions_json is None}")
        if descriptions_json is not None:
            logger.info(f"Descriptions_json length: {len(descriptions_json)}")
            logger.info(f"Descriptions_json first 100 chars: {descriptions_json[:100]}")
        
        # If descriptions_json is provided, try to parse it (使用参考文件的简单方法)
        if descriptions_json is not None and descriptions_json.strip():
            try:
                # 清理可能的格式化字符和多余空白
                cleaned_json = descriptions_json.strip()
                # 如果JSON被格式化打印过，可能包含多余的空格，需要更仔细的清理
                if cleaned_json.count('\n') > 20:  # 如果有很多换行，可能是格式化的
                    # 尝试重新格式化为紧凑的JSON
                    temp_data = json.loads(cleaned_json)
                    cleaned_json = json.dumps(temp_data, ensure_ascii=False)
                
                descriptions_data = json.loads(cleaned_json)
                logger.info("Using provided descriptions data")
            except Exception as e:
                logger.warning(f"Parsing provided descriptions failed: {e}, will generate data internally")
                descriptions_data = None
        
        # If no valid descriptions data, generate internally
        if not descriptions_data or descriptions_data.get("status") != "success":
            logger.info("Generating descriptions data internally...")
            
            # 1. Collect DKG data
            dkg_result = collect_dkg_data._run(student_id, problem_id)
            dkg_data = json.loads(dkg_result)
            
            # 2. Generate descriptions
            desc_result = generate_educational_descriptions._run(dkg_result)
            descriptions_data = json.loads(desc_result)
            
            if descriptions_data.get("status") != "success":
                raise ValueError("Internal descriptions generation failed")
        
        descriptions = descriptions_data.get("descriptions", {})
        
        # If upstream put descriptions in code fence, do lightweight cleaning
        def _strip_code_fence(text: str) -> str:
            if not isinstance(text, str):
                return str(text)
            t = text.strip()
            if t.startswith("```"):
                # Remove leading and trailing code block fences
                t = t.lstrip('`')
                # Remove possible language marker like json\n
                if '\n' in t:
                    t = t.split('\n', 1)[1]
                # Remove trailing fence
                if t.endswith("```"):
                    t = t[:-3]
            return t.strip()

        student_desc = _strip_code_fence(descriptions.get("student", ""))
        problem_desc = _strip_code_fence(descriptions.get("problem", ""))
        skill_desc = _strip_code_fence(descriptions.get("skill", ""))
        
        if not all([student_desc, problem_desc]):
            raise ValueError("Student or problem description is empty")
        
        result = {
            "processing_type": "semantic_embeddings_robust",
            "student_id": student_id,
            "problem_id": problem_id,
            "embeddings": {},
            "similarities": {},
            "status": "success",
            "data_source": "internal_generation" if descriptions_json is None or not descriptions_json.strip() else "provided_data"
        }
        
        # 1. Generate embeddings
        logger.info("Generating student cognitive embedding...")
        # Build student cognitive feature data
        student_profile = {
            "student_id": student_id,
            "description": student_desc,
            "learning_preferences": "Comprehensive Learning"
        }
        student_embedding_json = _get_student_cognitive_embedding._run(json.dumps(student_profile, ensure_ascii=False))
        student_embedding_data = json.loads(student_embedding_json)
        result["embeddings"]["student"] = student_embedding_data.get("embedding_vector", [])
        
        logger.info("Generating problem embedding...")
        # Build problem information data
        problem_info = {
            "problem_id": problem_id,
            "description": problem_desc,
            "domain": "Mathematics"
        }
        problem_embedding_json = _get_problem_embedding._run(json.dumps(problem_info, ensure_ascii=False))
        problem_embedding_data = json.loads(problem_embedding_json)
        result["embeddings"]["problem"] = problem_embedding_data.get("embedding_vector", [])
        
        # Skill embedding (optional, if skill description exists)
        if skill_desc and skill_desc.strip():
            logger.info("Generating skill embedding...")
            # Use problem embedding tool to process skill description
            skill_info = {
                "skill_description": skill_desc,
                "domain": "Mathematics"
            }
            skill_embedding_json = _get_problem_embedding._run(json.dumps(skill_info, ensure_ascii=False))
            skill_embedding_data = json.loads(skill_embedding_json)
            result["embeddings"]["skill"] = skill_embedding_data.get("embedding_vector", [])
        
        # 2. Calculate similarities
        student_embedding = result["embeddings"]["student"]
        problem_embedding = result["embeddings"]["problem"]
        
        if student_embedding and problem_embedding:
            logger.info("Calculating student-problem similarity...")
            similarity_json = _compute_embedding_similarity._run(
                json.dumps({"embedding_vector": student_embedding}), 
                json.dumps({"embedding_vector": problem_embedding})
            )
            similarity_data = json.loads(similarity_json)
            result["similarities"]["student_problem"] = similarity_data.get("cosine_similarity", 0.0)
        
        # If skill embedding exists, calculate more similarities
        if "skill" in result["embeddings"] and result["embeddings"]["skill"]:
            skill_embedding = result["embeddings"]["skill"]
            
            # Student-skill similarity
            if student_embedding:
                similarity_json = _compute_embedding_similarity._run(
                    json.dumps({"embedding_vector": student_embedding}), 
                    json.dumps({"embedding_vector": skill_embedding})
                )
                similarity_data = json.loads(similarity_json)
                result["similarities"]["student_skill"] = similarity_data.get("cosine_similarity", 0.0)
            
            # Problem-skill similarity
            if problem_embedding:
                similarity_json = _compute_embedding_similarity._run(
                    json.dumps({"embedding_vector": problem_embedding}), 
                    json.dumps({"embedding_vector": skill_embedding})
                )
                similarity_data = json.loads(similarity_json)
                result["similarities"]["problem_skill"] = similarity_data.get("cosine_similarity", 0.0)
        
        result["message"] = "Semantic embedding processing completed (enhanced version)"
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "processing_type": "semantic_embeddings_robust",
            "status": "error",
            "error": str(e),
            "message": "Embedding processing failed",
            "student_id": student_id,
            "problem_id": problem_id
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def process_semantic_embeddings(descriptions_json: str) -> str:
    """
    原版嵌入处理工具 - 基于descriptions生成embeddings并计算相似度（保持向后兼容）
    
    Args:
        descriptions_json: 来自generate_educational_descriptions工具的JSON数据
        
    Returns:
        JSON格式的embeddings和相似度数据
    """
    try:
        # 调试信息
        # print(f"[DEBUG] 接收到的descriptions_json类型: {type(descriptions_json)}")
        # print(f"[DEBUG] 接收到的descriptions_json内容: {descriptions_json}")
        
        # 直接解析JSON - 简化的方法，加入格式化清理
        if isinstance(descriptions_json, str):
            if not descriptions_json.strip():
                print("[DEBUG] descriptions_json是空字符串")
                return json.dumps({"status": "error", "message": "Empty input received"}, ensure_ascii=False)
            
            # 清理可能的格式化问题
            cleaned_json = descriptions_json.strip()
            try:
                # 先尝试直接解析
                descriptions_data = json.loads(cleaned_json)
            except json.JSONDecodeError as e:
                print(f"[DEBUG] 直接解析失败: {e}")
                # 如果失败，尝试清理格式化字符后再解析
                try:
                    # 重新格式化JSON以清理多余空格
                    temp_data = json.loads(cleaned_json)
                    cleaned_json = json.dumps(temp_data, ensure_ascii=False)
                    descriptions_data = json.loads(cleaned_json)
                    print("[DEBUG] 清理格式化字符后解析成功")
                except Exception as e2:
                    print(f"[DEBUG] 清理后仍解析失败: {e2}")
                    return json.dumps({"status": "error", "message": f"JSON parsing failed: {e2}"}, ensure_ascii=False)
        elif isinstance(descriptions_json, dict):
            descriptions_data = descriptions_json
        else:
            print(f"[DEBUG] 未知的数据类型: {type(descriptions_json)}")
            return json.dumps({"status": "error", "message": f"Invalid input type: {type(descriptions_json)}"}, ensure_ascii=False)
        
        # print(f"[DEBUG] 解析后的descriptions_data: {descriptions_data}")
        
        if descriptions_data.get("status") != "success":
            raise ValueError("输入的descriptions数据无效或生成失败")
        
        descriptions = descriptions_data.get("descriptions", {})
        # 若上游把描述放在 code fence 中，做一次轻量清洗
        def _strip_code_fence(text: str) -> str:
            if not isinstance(text, str):
                return str(text)
            t = text.strip()
            if t.startswith("```"):
                # 去掉首尾代码块围栏
                t = t.lstrip('`')
                # 去掉可能的语言标记如 json\n
                if '\n' in t:
                    t = t.split('\n', 1)[1]
                # 去掉末尾围栏
                if t.endswith("```"):
                    t = t[:-3]
            return t.strip()

        student_desc = _strip_code_fence(descriptions.get("student", ""))
        problem_desc = _strip_code_fence(descriptions.get("problem", ""))
        skill_desc = _strip_code_fence(descriptions.get("skill", ""))
        
        if not all([student_desc, problem_desc]):
            raise ValueError("学生或题目描述为空")
        
        result = {
            "processing_type": "semantic_embeddings",
            "student_id": descriptions_data.get("student_id"),
            "problem_id": descriptions_data.get("problem_id"),
            "embeddings": {},
            "similarities": {},
            "status": "success"
        }
        
        # 1. 生成embeddings
        logger.info("生成学生认知嵌入...")
        # 构建学生认知特征数据
        student_profile = {
            "student_id": descriptions_data.get("student_id"),
            "description": student_desc,
            "learning_preferences": "综合学习"
        }
        student_embedding_json = _get_student_cognitive_embedding._run(json.dumps(student_profile, ensure_ascii=False))
        student_embedding_data = json.loads(student_embedding_json)
        result["embeddings"]["student"] = student_embedding_data.get("embedding_vector", [])
        
        logger.info("生成题目嵌入...")
        # 构建题目信息数据
        problem_info = {
            "problem_id": descriptions_data.get("problem_id"),
            "description": problem_desc,
            "domain": "数学"
        }
        problem_embedding_json = _get_problem_embedding._run(json.dumps(problem_info, ensure_ascii=False))
        problem_embedding_data = json.loads(problem_embedding_json)
        result["embeddings"]["problem"] = problem_embedding_data.get("embedding_vector", [])
        
        # 技能嵌入（可选，如果有技能描述）
        if skill_desc and skill_desc.strip():
            logger.info("生成技能嵌入...")
            # 使用题目嵌入工具处理技能描述
            skill_info = {
                "skill_description": skill_desc,
                "domain": "数学"
            }
            skill_embedding_json = _get_problem_embedding._run(json.dumps(skill_info, ensure_ascii=False))
            skill_embedding_data = json.loads(skill_embedding_json)
            result["embeddings"]["skill"] = skill_embedding_data.get("embedding_vector", [])
        
        # 2. 计算相似度
        student_embedding = result["embeddings"]["student"]
        problem_embedding = result["embeddings"]["problem"]
        
        if student_embedding and problem_embedding:
            logger.info("计算学生-题目相似度...")
            similarity_json = _compute_embedding_similarity._run(
                json.dumps({"embedding_vector": student_embedding}), 
                json.dumps({"embedding_vector": problem_embedding})
            )
            similarity_data = json.loads(similarity_json)
            result["similarities"]["student_problem"] = similarity_data.get("cosine_similarity", 0.0)
        
        # 如果有技能嵌入，计算更多相似度
        if "skill" in result["embeddings"] and result["embeddings"]["skill"]:
            skill_embedding = result["embeddings"]["skill"]
            
            # 学生-技能相似度
            if student_embedding:
                similarity_json = _compute_embedding_similarity._run(
                    json.dumps({"embedding_vector": student_embedding}), 
                    json.dumps({"embedding_vector": skill_embedding})
                )
                similarity_data = json.loads(similarity_json)
                result["similarities"]["student_skill"] = similarity_data.get("cosine_similarity", 0.0)
            
            # 题目-技能相似度
            if problem_embedding:
                similarity_json = _compute_embedding_similarity._run(
                    json.dumps({"embedding_vector": problem_embedding}), 
                    json.dumps({"embedding_vector": skill_embedding})
                )
                similarity_data = json.loads(similarity_json)
                result["similarities"]["problem_skill"] = similarity_data.get("cosine_similarity", 0.0)
        
        result["message"] = "语义嵌入处理完成"
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "processing_type": "semantic_embeddings",
            "status": "error",
            "error": str(e),
            "message": "语义嵌入处理失败"
        }
        logger.error(f"语义嵌入处理失败: {e}")
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def call_autogen_education_analysis_team(student_id: str, problem_id: str) -> str:
    """
    调用AutoGen教育信息分析智能体组进行多维度教育信息分析
    
    Args:
        student_id: 学生ID
        problem_id: 题目ID
        
    Returns:
        包含student_description、problem_description、skill_description的JSON格式分析结果
    """
    try:
        if _call_autogen_team is None:
            # 降级模式：先收集DKG数据，然后生成详细描述
            logger.info("AutoGen不可用，使用DKG数据生成详细分析")
            
            # 1. 收集DKG数据
            dkg_result = collect_dkg_data._run(student_id, problem_id)
            dkg_data = json.loads(dkg_result)
            
            # 2. 生成教育描述
            desc_result = generate_educational_descriptions._run(dkg_result)
            desc_data = json.loads(desc_result)
            
            if desc_data.get("status") == "success":
                descriptions = desc_data.get("descriptions", {})
                fallback_result = {
                    "status": "fallback",
                    "message": "AutoGen不可用，使用DKG数据生成分析",
                    "student_description": descriptions.get("student", f"学生{student_id}的基础特征分析"),
                    "problem_description": descriptions.get("problem", f"题目{problem_id}的基础特征分析"),
                    "skill_description": descriptions.get("skill", "相关技能的基础特征分析")
                }
            else:
                fallback_result = {
                    "status": "fallback",
                    "message": "AutoGen不可用且DKG数据生成失败，使用基础模板",
                    "student_description": f"学生{student_id}的基础特征：需要个性化教学方法和认知诊断支持",
                    "problem_description": f"题目{problem_id}的基础特征：具有特定知识点要求和认知挑战",
                    "skill_description": "相关技能的基础特征：需要系统性培养和评估"
                }
            return json.dumps(fallback_result, ensure_ascii=False, indent=2)
        
        # 调用AutoGen智能体组
        result = _call_autogen_team(student_id, problem_id)
        
        # 解析AutoGen结果，确保符合期望格式
        try:
            autogen_data = json.loads(result)
            # 如果AutoGen结果不包含必需字段，使用DKG数据补充
            if not all(key in autogen_data for key in ["student_description", "problem_description", "skill_description"]):
                logger.warning("AutoGen结果缺少必需字段，使用DKG数据补充")
                
                # 收集DKG数据作为备用
                dkg_result = collect_dkg_data._run(student_id, problem_id) 
                desc_result = generate_educational_descriptions._run(dkg_result)
                desc_data = json.loads(desc_result)
                
                if desc_data.get("status") == "success":
                    descriptions = desc_data.get("descriptions", {})
                    # 补充缺失的字段
                    if "student_description" not in autogen_data:
                        autogen_data["student_description"] = descriptions.get("student", f"学生{student_id}的基础特征分析")
                    if "problem_description" not in autogen_data:
                        autogen_data["problem_description"] = descriptions.get("problem", f"题目{problem_id}的基础特征分析")
                    if "skill_description" not in autogen_data:
                        autogen_data["skill_description"] = descriptions.get("skill", "相关技能的基础特征分析")
                    
                    return json.dumps(autogen_data, ensure_ascii=False, indent=2)
            
            return result
            
        except json.JSONDecodeError:
            logger.warning("AutoGen结果JSON解析失败，使用DKG数据")
            # AutoGen结果格式有问题，回退到DKG数据
            dkg_result = collect_dkg_data._run(student_id, problem_id)
            desc_result = generate_educational_descriptions._run(dkg_result)
            desc_data = json.loads(desc_result)
            
            if desc_data.get("status") == "success":
                descriptions = desc_data.get("descriptions", {})
                fallback_result = {
                    "status": "error_fallback",
                    "message": f"AutoGen结果解析失败，使用DKG数据: {str(result)[:100]}",
                    "student_description": descriptions.get("student", f"学生{student_id}的基础特征分析"),
                    "problem_description": descriptions.get("problem", f"题目{problem_id}的基础特征分析"),
                    "skill_description": descriptions.get("skill", "相关技能的基础特征分析")
                }
                return json.dumps(fallback_result, ensure_ascii=False, indent=2)
            
            # 最后的备用方案
            return result
        
    except Exception as e:
        error_result = {
            "status": "error",
            "message": f"AutoGen教育分析智能体组调用失败: {str(e)}",
            "student_description": f"学生{student_id}的基础信息分析（错误恢复模式）",
            "problem_description": f"题目{problem_id}的基础内容分析（错误恢复模式）",
            "skill_description": "相关技能的基础特征分析（错误恢复模式）"
        }
        logger.error(f"AutoGen教育分析智能体组调用失败: {e}")
        return json.dumps(error_result, ensure_ascii=False, indent=2)
