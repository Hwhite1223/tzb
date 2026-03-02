#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学习路径规划工具
基于认知诊断结果和教育描述生成个性化学习路径
现在包含多模态图片识别功能
"""

import json
import os
import logging
from typing import Dict, Any, List, Optional
from crewai.tools import tool
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


def _resolve_image_full_path_for_planning(image_path: str) -> str:
    """解析并定位题目图片的真实绝对路径（学习路径规划专用）"""
    # 预处理
    candidate = (image_path or "").strip().strip('"').strip("'")
    if not candidate:
        return image_path

    # 绝对路径直接返回
    if os.path.isabs(candidate) and os.path.exists(candidate):
        return os.path.normpath(candidate)

    # 计算项目内 question 目录：.../crewAI/question
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(current_dir, "..", "..", "..", ".."))
    crewai_question_dir = os.path.join(project_root, "crewAI", "question")

    def _strip_prefix(path: str) -> str:
        normalized = path.replace("\\", "/")
        for prefix in ("@question/", "question/", "./question/"):
            if normalized.startswith(prefix):
                return normalized[len(prefix):]
        return path

    # 去掉别名前缀，还原为相对文件名
    relative_name = _strip_prefix(candidate)

    # 候选路径顺序：
    candidates = [
        os.path.join(crewai_question_dir, relative_name),
        os.path.join("question", relative_name),
        candidate,
    ]

    for p in candidates:
        if os.path.exists(p):
            return os.path.normpath(p)

    # 没找到则回退为标准的 crewAI/question 下路径
    return os.path.normpath(os.path.join(crewai_question_dir, relative_name))


@tool
def analyze_problem_image_for_learning(problem_id: str, analysis_type: str = "basic") -> str:
    """
    为学习路径规划分析题目图片 - 专门用于学习路径规划的多模态图片分析工具
    
    Args:
        problem_id: 题目ID
        analysis_type: 分析类型，"basic"为基础描述，"deep"为深度分析
        
    Returns:
        图片分析结果，用于学习路径规划
    """
    try:
        # 导入多模态工具
        from .multimodal_tools import analyze_image_phase1, analyze_image_phase2
        
        # 构建图片路径
        image_path = f"{problem_id}.png"
        full_path = _resolve_image_full_path_for_planning(image_path)
        
        if not os.path.exists(full_path):
            return json.dumps({
                "status": "no_image",
                "message": f"No image found for problem {problem_id}",
                "image_path": image_path,
                "analysis_for": "learning_path_planning"
            }, ensure_ascii=False, indent=2)
        
        logger.info(f"Analyzing image for learning path planning: {full_path}")
        
        result = {
            "status": "success",
            "problem_id": problem_id,
            "image_path": image_path,
            "analysis_for": "learning_path_planning",
            "analysis_type": analysis_type
        }
        
        if analysis_type == "basic":
            # 基础图片内容描述
            image_description = analyze_image_phase1._run(image_path)
            result["basic_analysis"] = image_description
            result["message"] = "Basic image analysis completed for learning path planning"
        elif analysis_type == "deep":
            # 深度认知分析（需要题目文本，这里先做基础分析）
            image_description = analyze_image_phase1._run(image_path)
            result["deep_analysis"] = image_description
            result["message"] = "Deep image analysis completed for learning path planning"
            result["note"] = "Deep analysis requires problem text - using basic analysis for now"
        else:
            # 两种分析都做
            basic_analysis = analyze_image_phase1._run(image_path)
            result["basic_analysis"] = basic_analysis
            result["message"] = "Comprehensive image analysis completed for learning path planning"
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "status": "error",
            "problem_id": problem_id,
            "error": str(e),
            "message": "Image analysis failed for learning path planning",
            "analysis_for": "learning_path_planning"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


def _get_path_planning_data_internal(student_id: str, problem_id: str) -> tuple:
    """内部获取学习路径规划所需的数据"""
    try:
        # 导入需要的工具（避免循环导入）
        from .integrated_tools import collect_dkg_data, generate_educational_descriptions
        from .enhanced_orcdf_model import run_enhanced_orcdf_diagnosis
        
        logger.info("🔍 内部获取教育描述数据...")
        dkg_result = collect_dkg_data._run(student_id, problem_id)
        logger.info(f"📊 DKG数据收集结果长度: {len(dkg_result) if dkg_result else 0}")
        
        descriptions_result = generate_educational_descriptions._run(dkg_result)
        logger.info(f"📝 教育描述生成结果长度: {len(descriptions_result) if descriptions_result else 0}")
        descriptions_data = json.loads(descriptions_result)
        
        logger.info("🔬 内部获取诊断数据...")
        diagnosis_result = run_enhanced_orcdf_diagnosis._run(student_id, problem_id, "", "")
        logger.info(f"🎯 认知诊断结果长度: {len(diagnosis_result) if diagnosis_result else 0}")
        diagnosis_data = json.loads(diagnosis_result)
        
        logger.info("✅ 内部数据获取完成")
        return descriptions_data, diagnosis_data
    except Exception as e:
        logger.error(f"❌ 内部数据获取失败: {e}")
        logger.error(f"❌ 错误类型: {type(e).__name__}")
        return None, None


@tool
def generate_learning_path(student_id: str = "", problem_id: str = "", learning_goals: str = "Improve overall mastery", descriptions_json: Optional[str] = None, diagnosis_json: Optional[str] = None) -> str:
    """
    提供学习路径规划所需的基础数据 - 让智能体根据数据自由生成个性化学习路径
    
    Args:
        student_id: Student ID (if provided, will retrieve data internally)
        problem_id: Problem ID (if provided, will retrieve data internally)
        learning_goals: Learning goal description
        descriptions_json: Optional description data (if empty will be retrieved internally)
        diagnosis_json: Optional diagnosis data (if empty will be retrieved internally)
        
    Returns:
        包含学生、问题、技能描述和诊断结果的基础数据，供智能体生成个性化学习路径
    """
    try:
        logger.info("🚀 学习路径规划数据收集工具启动")
        logger.info(f"📋 输入参数: student_id={student_id}, problem_id={problem_id}, learning_goals={learning_goals}")
        
        # 获取或使用提供的数据
        descriptions_data = None
        diagnosis_data = None
        
        if descriptions_json and str(descriptions_json).strip():
            logger.info("✅ 使用提供的描述数据")
            descriptions_data = json.loads(str(descriptions_json))
        if diagnosis_json and str(diagnosis_json).strip():
            logger.info("✅ 使用提供的诊断数据")
            diagnosis_data = json.loads(str(diagnosis_json))
            
        # If no data provided and student_id and problem_id are available, retrieve internally
        if (not descriptions_data or not diagnosis_data) and student_id and problem_id:
            logger.info(f"🔄 内部检索学生 {student_id} 和题目 {problem_id} 的数据...")
            descriptions_data, diagnosis_data = _get_path_planning_data_internal(student_id, problem_id)
            logger.info(f"📥 内部检索完成: descriptions={bool(descriptions_data)}, diagnosis={bool(diagnosis_data)}")
        
        if not descriptions_data or not diagnosis_data:
            logger.error("❌ 缺少必需的描述数据或诊断数据")
            raise ValueError("Missing required description data or diagnosis data")
        
        logger.info("📊 准备学习路径规划基础数据...")
        
        # 提取核心信息供智能体使用
        student_desc = descriptions_data.get("descriptions", {}).get("student", "")
        problem_desc = descriptions_data.get("descriptions", {}).get("problem", "")
        skill_desc = descriptions_data.get("descriptions", {}).get("skill", "")
        
        # 提取诊断信息
        orcdf_result = diagnosis_data.get("orcdf_diagnosis", {}) or diagnosis_data
        overall_mastery = orcdf_result.get("overall_mastery", 0.5)
        weak_skills = orcdf_result.get("weak_skills", {})
        strong_skills = orcdf_result.get("strong_skills", {})
        
        # 提取嵌入分析信息
        embedding_analysis = diagnosis_data.get("embedding_analysis", {})
        similarities = embedding_analysis.get("similarities", {})
        
        # 构建供智能体使用的基础数据
        planning_data = {
            "基础信息": {
                "学生ID": student_id,
                "题目ID": problem_id, 
                "学习目标": learning_goals,
                "数据收集时间": datetime.now().isoformat()
            },
            "学生分析": {
                "详细描述": student_desc,
                "当前掌握度": overall_mastery,
                "表现等级": "优秀" if overall_mastery > 0.8 else "良好" if overall_mastery > 0.6 else "中等" if overall_mastery > 0.4 else "需要提升"
            },
            "问题分析": {
                "详细描述": problem_desc,
                "学生-问题匹配度": similarities.get("student_problem", 0)
            },
            "技能分析": {
                "详细描述": skill_desc,
                "问题-技能相关性": similarities.get("problem_skill", 1.0),
                "薄弱技能": weak_skills,
                "优势技能": strong_skills
            },
            "诊断洞察": {
                "认知诊断类型": diagnosis_data.get("diagnosis_type", "ORCDF"),
                "嵌入增强": diagnosis_data.get("embedding_enhanced", False),
                "关键发现": diagnosis_data.get("comprehensive_analysis", {}).get("key_insights", [])
            },
            "智能体指引": {
                "任务要求": "基于以上数据生成个性化学习路径，包含具体的学习阶段、活动安排、资源推荐和评估方案",
                "创造性要求": "根据学生的具体情况和薄弱环节，设计有针对性的学习活动和练习",
                "输出语言": "中文",
                "特别关注": [
                    f"学生掌握度为{overall_mastery:.2f}，需要{'巩固优势' if overall_mastery > 0.7 else '重点提升'}",
                    f"学生-问题匹配度为{similarities.get('student_problem', 0):.2f}，{'适合当前难度' if similarities.get('student_problem', 0) > 0 else '需要调整难度'}",
                    "根据薄弱技能和优势技能设计差异化学习策略"
                ]
            }
        }
        
        logger.info("✅ 学习路径规划基础数据准备完成")
        return json.dumps(planning_data, ensure_ascii=False, indent=2)
        
    except Exception as e:
        logger.error(f"❌ 学习路径规划数据收集失败: {e}")
        error_result = {
            "错误": str(e),
            "状态": "数据收集失败",
            "建议": "请检查输入数据的完整性"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)

# 其他辅助函数保持不变...
        
    except Exception as e:
        error_result = {
            "planning_type": "personalized_learning_path",
            "status": "error",
            "error": str(e),
            "message": "Learning path planning failed"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


def generate_adaptive_path(mastery_prob: float, confidence: float, skill_analysis: Dict, 
                          student_desc: str, problem_desc: str, skill_desc: str) -> Dict[str, Any]:
    """Generate adaptive learning path (Chinese content for educators)"""
    
    logger.info(f"🔧 生成自适应路径: 掌握度={mastery_prob:.3f}, 置信度={confidence:.3f}")
    logger.info(f"📄 基于真实描述生成个性化内容:")
    logger.info(f"  - 学生描述: {student_desc[:50]}...")
    logger.info(f"  - 问题描述: {problem_desc[:50]}...")
    logger.info(f"  - 技能描述: {skill_desc[:50]}...")
    
    path = {
        "difficulty_level": determine_difficulty_level(mastery_prob, confidence),
        "learning_phases": [],
        "recommended_resources": [],
        "assessment_strategy": {},
        "time_estimation": {}
    }
    
    logger.info(f"📊 确定难度级别: {path['difficulty_level']}")
    
    # 基于掌握度确定学习阶段，并融入真实描述信息
    if mastery_prob < 0.3:
        # 基础薄弱 - 重点补强
        logger.info("🎯 学习策略: 基础薄弱，重点补强")
        path["learning_phases"] = [
            {
                "phase": "基础巩固",
                "duration": "2-3周",
                "objectives": ["理解核心概念", "建立基础技能", "消除知识盲点"],
                "activities": [
                    f"基于{skill_desc[:20]}的概念回顾",
                    "简化例题练习", 
                    "概念图构建",
                    "同伴讨论"
                ],
                "success_criteria": "基础测试达到60%以上正确率",
                "personalized_note": f"针对学生特点: {student_desc[:50]}..."
            },
            {
                "phase": "技能应用",
                "duration": "2-3周", 
                "objectives": ["应用基础技能", "解决简单问题", "提升解题信心"],
                "activities": [
                    "引导式练习",
                    f"基于{problem_desc[:20]}的错误分析",
                    "策略分享",
                    "进度跟踪"
                ],
                "success_criteria": "应用练习达到70%以上正确率"
            }
        ]
    elif mastery_prob < 0.7:
        # 中等掌握 - 提升优化
        logger.info("🎯 学习策略: 中等掌握，提升优化")
        path["learning_phases"] = [
            {
                "phase": "技能强化", 
                "duration": "2周",
                "objectives": ["巩固现有技能", "识别薄弱环节", "提升解题效率"],
                "activities": [
                    f"针对{skill_desc[:20]}的专项练习",
                    "题型分类训练",
                    "速度训练",
                    "自我评估"
                ],
                "success_criteria": "综合测试达到75%以上正确率",
                "personalized_note": f"考虑学生特征: {student_desc[:50]}..."
            },
            {
                "phase": "能力拓展",
                "duration": "2-3周",
                "objectives": ["挑战复杂问题", "发展高阶思维", "增强迁移能力"],
                "activities": [
                    f"基于{problem_desc[:20]}的综合应用题",
                    "创新解法探索", 
                    "跨领域连接",
                    "同伴教学"
                ],
                "success_criteria": "挑战题目达到60%以上正确率"
            }
        ]
    else:
        # 高掌握度 - 深度拓展
        logger.info("🎯 学习策略: 高掌握度，深度拓展")
        path["learning_phases"] = [
            {
                "phase": "深度探索",
                "duration": "1-2周",
                "objectives": ["深化理解", "探索变式", "发现规律"],
                "activities": [
                    f"基于{skill_desc[:20]}的开放性问题",
                    "研究性学习",
                    "创新实践",
                    "知识整合"
                ],
                "success_criteria": "能够独立探索和解决新颖问题",
                "personalized_note": f"发挥学生优势: {student_desc[:50]}..."
            },
            {
                "phase": "知识迁移",
                "duration": "2-3周",
                "objectives": ["跨领域应用", "创新思维", "领导学习"],
                "activities": [
                    "项目式学习",
                    "同伴指导",
                    "知识分享",
                    "创新挑战"
                ],
                "success_criteria": "能够指导他人并创新解决方案"
            }
        ]
    
    # 生成推荐资源 - 基于真实内容个性化
    path["recommended_resources"] = generate_personalized_resources(mastery_prob, skill_analysis, student_desc, problem_desc, skill_desc)
    
    # 生成评估策略
    path["assessment_strategy"] = generate_assessment_strategy(mastery_prob, confidence)
    
    # 估算学习时间
    path["time_estimation"] = generate_time_estimation(path["learning_phases"])
    
    return path


def generate_personalized_resources(mastery_prob: float, skill_analysis: Dict, student_desc: str, problem_desc: str, skill_desc: str) -> List[Dict[str, str]]:
    """生成个性化学习资源"""
    resources = []
    
    if mastery_prob < 0.3:
        resources.extend([
            {"type": "视频教程", "title": f"基于{skill_desc[:15]}的基础概念讲解", "priority": "高"},
            {"type": "练习题库", "title": f"针对{problem_desc[:15]}类型的基础题训练", "priority": "高"},
            {"type": "互动软件", "title": "概念可视化工具", "priority": "中"},
            {"type": "学习指南", "title": f"适合{student_desc[:15]}特点的学习方法", "priority": "中"}
        ])
    elif mastery_prob < 0.7:
        resources.extend([
            {"type": "综合练习", "title": f"基于{skill_desc[:15]}的技能整合训练", "priority": "高"},
            {"type": "案例分析", "title": f"{problem_desc[:15]}实际应用案例", "priority": "高"},
            {"type": "在线课程", "title": "进阶技能课程", "priority": "中"},
            {"type": "讨论社区", "title": "学习交流平台", "priority": "中"}
        ])
    else:
        resources.extend([
            {"type": "研究项目", "title": f"基于{skill_desc[:15]}的深度探索项目", "priority": "高"},
            {"type": "专业文献", "title": f"{problem_desc[:15]}领域前沿知识", "priority": "中"},
            {"type": "创新平台", "title": "创意实现工具", "priority": "中"},
            {"type": "导师网络", "title": "智能体指导资源", "priority": "低"}
        ])
    
    return resources
    
    # 生成推荐资源
    path["recommended_resources"] = generate_resources(mastery_prob, skill_analysis)
    
    # 生成评估策略
    path["assessment_strategy"] = generate_assessment_strategy(mastery_prob, confidence)
    
    # 估算学习时间
    path["time_estimation"] = generate_time_estimation(path["learning_phases"])
    
    return path


def determine_difficulty_level(mastery_prob: float, confidence: float) -> str:
    """确定学习难度级别"""
    if mastery_prob < 0.3:
        return "基础级" if confidence > 0.6 else "入门级"
    elif mastery_prob < 0.7:
        return "中级" if confidence > 0.6 else "基础级"  
    else:
        return "高级" if confidence > 0.7 else "中级"


def generate_resources(mastery_prob: float, skill_analysis: Dict) -> List[Dict[str, str]]:
    """生成标准学习资源（向后兼容）"""
    return generate_personalized_resources(mastery_prob, skill_analysis, "", "", "")


def generate_assessment_strategy(mastery_prob: float, confidence: float) -> Dict[str, Any]:
    """生成评估策略"""
    strategy = {
        "frequency": "每周一次" if mastery_prob < 0.5 else "每两周一次",
        "methods": [],
        "feedback_type": "即时反馈" if confidence < 0.6 else "延迟反馈",
        "adjustment_triggers": []
    }
    
    if mastery_prob < 0.3:
        strategy["methods"] = ["诊断性测试", "形成性评估", "同伴互评"]
        strategy["adjustment_triggers"] = ["连续3次测试低于50%", "学习动机显著下降"]
    elif mastery_prob < 0.7:
        strategy["methods"] = ["综合测试", "项目评估", "自我评估"]
        strategy["adjustment_triggers"] = ["进步停滞2周以上", "挑战题正确率低于40%"]
    else:
        strategy["methods"] = ["创新评估", "同伴教学评估", "智能体评议"]
        strategy["adjustment_triggers"] = ["缺乏挑战性", "迁移能力不足"]
    
    return strategy


def generate_time_estimation(learning_phases: List[Dict]) -> Dict[str, str]:
    """生成时间估算"""
    total_weeks = 0
    for phase in learning_phases:
        duration = phase.get("duration", "1周")
        if "周" in duration:
            weeks = duration.split("-")[0] if "-" in duration else duration.split("周")[0]
            total_weeks += int(weeks)
    
    return {
        "total_duration": f"{total_weeks}周",
        "daily_time": "30-60分钟",
        "weekly_time": "3-5小时",
        "completion_date": (datetime.now() + timedelta(weeks=total_weeks)).strftime("%Y-%m-%d")
    }


def generate_path_summary(learning_path: Dict[str, Any]) -> Dict[str, Any]:
    """生成路径摘要"""
    phases = learning_path.get("learning_phases", [])
    
    return {
        "total_phases": len(phases),
        "difficulty_level": learning_path.get("difficulty_level"),
        "estimated_duration": learning_path.get("time_estimation", {}).get("total_duration"),
        "key_objectives": [phase.get("objectives", []) for phase in phases],
        "success_indicators": [phase.get("success_criteria") for phase in phases],
        "resource_count": len(learning_path.get("recommended_resources", []))
    }
