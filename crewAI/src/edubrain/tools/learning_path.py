#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学习路径规划工具
基于认知诊断结果生成个性化学习路径和建议
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from crewai.tools import tool

logger = logging.getLogger(__name__)

class LearningPathPlanner:
    """学习路径规划器"""
    
    def __init__(self):
        """初始化路径规划器"""
        # 技能依赖关系图
        self.skill_dependencies = {
            "基础数学": [],
            "代数运算": ["基础数学"],
            "几何图形": ["基础数学"],
            "函数概念": ["代数运算"],
            "空间想象": ["几何图形"],
            "数学推理": ["代数运算", "几何图形"],
            "概率统计": ["数学推理"],
            "微积分": ["函数概念", "数学推理"]
        }
        
        # 学习资源库
        self.learning_resources = {
            "基础数学": {
                "视频课程": ["基础数学概念讲解", "数的运算与性质"],
                "练习题库": ["基础计算练习", "数感培养题组"],
                "学习时长": "2-3周",
                "难度等级": 1
            },
            "代数运算": {
                "视频课程": ["代数基础", "方程求解技巧"],
                "练习题库": ["代数简化练习", "方程组求解"],
                "学习时长": "3-4周", 
                "难度等级": 2
            },
            "几何图形": {
                "视频课程": ["平面几何基础", "空间几何入门"],
                "练习题库": ["图形识别", "几何计算"],
                "学习时长": "3-4周",
                "难度等级": 2
            },
            "函数概念": {
                "视频课程": ["函数定义与性质", "常见函数类型"],
                "练习题库": ["函数计算", "函数图像分析"],
                "学习时长": "4-5周",
                "难度等级": 3
            },
            "空间想象": {
                "视频课程": ["3D几何可视化", "空间变换"],
                "练习题库": ["立体图形", "空间关系判断"],
                "学习时长": "3-4周",
                "难度等级": 3
            },
            "数学推理": {
                "视频课程": ["逻辑推理方法", "数学证明技巧"],
                "练习题库": ["推理训练", "证明练习"],
                "学习时长": "4-6周",
                "难度等级": 4
            },
            "概率统计": {
                "视频课程": ["概率基础", "统计方法"],
                "练习题库": ["概率计算", "数据分析"],
                "学习时长": "4-5周",
                "难度等级": 4
            }
        }
        
        # 学习策略模板
        self.learning_strategies = {
            "视觉型": {
                "主要方法": ["图像化学习", "思维导图", "几何可视化"],
                "推荐资源": ["动画演示", "图形工具", "可视化软件"],
                "注意事项": ["多用图表", "减少纯文字", "增加实物操作"]
            },
            "听觉型": {
                "主要方法": ["音频学习", "讨论交流", "口头复述"],
                "推荐资源": ["音频课程", "在线讨论", "语音练习"],
                "注意事项": ["多听少看", "增加口语表达", "音乐背景学习"]
            },
            "动手型": {
                "主要方法": ["实践操作", "动手实验", "项目学习"],
                "推荐资源": ["实验工具", "编程练习", "制作模型"],
                "注意事项": ["理论结合实践", "多做少说", "项目驱动"]
            },
            "综合型": {
                "主要方法": ["多模态学习", "交替使用", "全面发展"],
                "推荐资源": ["综合课程", "多样化练习", "混合学习"],
                "注意事项": ["保持平衡", "避免偏科", "全面提升"]
            }
        }
    
    def analyze_weak_skills(self, skill_mastery: Dict[str, float], threshold: float = 0.6) -> List[str]:
        """分析薄弱技能"""
        weak_skills = []
        for skill, mastery in skill_mastery.items():
            if mastery < threshold:
                weak_skills.append(skill)
        return weak_skills
    
    def generate_learning_path(self, weak_skills: List[str], learning_style: str = "综合型") -> Dict[str, Any]:
        """生成学习路径"""
        if not weak_skills:
            return {
                "message": "恭喜！暂无需要重点提升的技能",
                "suggestion": "继续保持现有水平，可以挑战更高难度的题目"
            }
        
        # 根据依赖关系排序
        ordered_skills = self._order_skills_by_dependency(weak_skills)
        
        # 生成学习计划
        learning_plan = []
        total_weeks = 0
        
        for i, skill in enumerate(ordered_skills):
            if skill in self.learning_resources:
                resource = self.learning_resources[skill]
                weeks = int(resource["学习时长"].split("-")[0])
                total_weeks += weeks
                
                plan_item = {
                    "序号": i + 1,
                    "技能名称": skill,
                    "优先级": "高" if i < 2 else "中" if i < 4 else "低",
                    "预计时长": resource["学习时长"],
                    "难度等级": resource["难度等级"],
                    "学习资源": resource,
                    "学习策略": self.learning_strategies.get(learning_style, self.learning_strategies["综合型"])
                }
                learning_plan.append(plan_item)
        
        return {
            "学习路径": learning_plan,
            "总体规划": {
                "薄弱技能数": len(weak_skills),
                "预计总时长": f"{total_weeks}-{total_weeks + len(ordered_skills)}周",
                "学习风格": learning_style,
                "建议学习频率": "每周3-4次，每次1-2小时"
            },
            "关键建议": self._generate_key_suggestions(weak_skills, learning_style)
        }
    
    def _order_skills_by_dependency(self, skills: List[str]) -> List[str]:
        """根据依赖关系对技能排序"""
        ordered = []
        remaining = skills.copy()
        
        # 简单的拓扑排序
        while remaining:
            # 找到没有未满足依赖的技能
            for skill in remaining:
                dependencies = self.skill_dependencies.get(skill, [])
                if not dependencies or all(dep not in remaining for dep in dependencies):
                    ordered.append(skill)
                    remaining.remove(skill)
                    break
            else:
                # 如果所有技能都有依赖，按原顺序添加
                ordered.extend(remaining)
                break
        
        return ordered
    
    def _generate_key_suggestions(self, weak_skills: List[str], learning_style: str) -> List[str]:
        """生成关键建议"""
        suggestions = []
        
        if len(weak_skills) > 3:
            suggestions.append("建议分阶段学习，每次专注1-2个技能，避免贪多嚼不烂")
        
        if "基础数学" in weak_skills:
            suggestions.append("基础数学是根基，建议优先加强，为后续学习打好基础")
        
        if learning_style == "视觉型":
            suggestions.append("充分利用图形化学习资源，多做几何和图表相关练习")
        elif learning_style == "听觉型":
            suggestions.append("建议多听课程音频，可以尝试录制自己的学习笔记")
        elif learning_style == "动手型":
            suggestions.append("理论学习要结合实际操作，可以尝试编程或制作模型")
        
        suggestions.append("建议定期复习已学内容，巩固学习效果")
        suggestions.append("遇到困难时及时寻求帮助，不要独自纠结太久")
        
        return suggestions
    
    def generate_practice_recommendations(self, target_skills: List[str], current_level: str = "中等") -> Dict[str, Any]:
        """生成练习建议"""
        if current_level == "初级":
            difficulty_range = [1, 2]
            practice_intensity = "每日30-45分钟"
        elif current_level == "中等":
            difficulty_range = [2, 3]
            practice_intensity = "每日45-60分钟"
        else:  # 高级
            difficulty_range = [3, 4]
            practice_intensity = "每日60-90分钟"
        
        recommendations = []
        for skill in target_skills:
            if skill in self.learning_resources:
                resource = self.learning_resources[skill]
                if resource["难度等级"] in difficulty_range:
                    recommendations.append({
                        "技能": skill,
                        "推荐练习": resource["练习题库"],
                        "练习强度": practice_intensity,
                        "重点关注": f"该技能的{resource['难度等级']}级内容"
                    })
        
        return {
            "练习建议": recommendations,
            "总体策略": {
                "当前水平": current_level,
                "建议强度": practice_intensity,
                "练习原则": ["循序渐进", "及时反馈", "错题重做", "定期测评"]
            }
        }


# 全局路径规划器实例
_path_planner: Optional[LearningPathPlanner] = None

def get_path_planner() -> LearningPathPlanner:
    """获取全局路径规划器实例"""
    global _path_planner
    if _path_planner is None:
        _path_planner = LearningPathPlanner()
    return _path_planner


@tool
def generate_learning_path(diagnosis_result: str, learning_style: str = "综合型") -> str:
    """
    基于诊断结果生成个性化学习路径
    
    Args:
        diagnosis_result: 认知诊断结果（JSON格式）
        learning_style: 学习风格（视觉型/听觉型/动手型/综合型）
        
    Returns:
        JSON格式的学习路径规划
    """
    try:
        # 解析诊断结果
        if isinstance(diagnosis_result, str):
            diagnosis_data = json.loads(diagnosis_result)
        else:
            diagnosis_data = diagnosis_result
        
        planner = get_path_planner()
        
        # 提取技能掌握度信息
        skill_mastery = {}
        
        # 从不同可能的数据结构中提取技能信息
        if "skill_analysis" in diagnosis_data and "skill_mastery" in diagnosis_data["skill_analysis"]:
            skill_mastery = diagnosis_data["skill_analysis"]["skill_mastery"]
        elif "skill_mastery" in diagnosis_data:
            skill_mastery = diagnosis_data["skill_mastery"]
        elif "mastery_scores" in diagnosis_data:
            skill_mastery = diagnosis_data["mastery_scores"]
        
        # 如果没有找到技能信息，生成默认分析
        if not skill_mastery:
            skill_mastery = {
                "基础数学": 0.65,
                "代数运算": 0.45,
                "几何图形": 0.70,
                "数学推理": 0.55
            }
        
        # 分析薄弱技能
        weak_skills = planner.analyze_weak_skills(skill_mastery)
        
        # 生成学习路径
        learning_path = planner.generate_learning_path(weak_skills, learning_style)
        
        # 生成练习建议
        practice_recommendations = planner.generate_practice_recommendations(weak_skills)
        
        # 组合最终结果
        result = {
            "路径规划类型": "个性化学习路径",
            "技能分析": {
                "当前掌握度": skill_mastery,
                "薄弱技能": weak_skills,
                "学习风格": learning_style
            },
            "学习路径": learning_path,
            "练习建议": practice_recommendations,
            "生成时间": datetime.now().isoformat()
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "路径规划类型": "个性化学习路径",
            "error": str(e),
            "status": "failed",
            "fallback_suggestion": "建议从基础数学开始系统性复习，循序渐进提升各项技能"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def generate_remedial_plan(weak_skills: str, urgency_level: str = "中等") -> str:
    """
    生成针对性的补救计划
    
    Args:
        weak_skills: 薄弱技能列表（JSON格式）
        urgency_level: 紧急程度（紧急/中等/不急）
        
    Returns:
        JSON格式的补救计划
    """
    try:
        # 解析薄弱技能
        if isinstance(weak_skills, str):
            skills_list = json.loads(weak_skills)
        else:
            skills_list = weak_skills
        
        planner = get_path_planner()
        
        # 根据紧急程度调整计划
        if urgency_level == "紧急":
            time_multiplier = 0.7
            intensity = "高强度"
            focus_count = min(2, len(skills_list))
        elif urgency_level == "不急":
            time_multiplier = 1.3
            intensity = "轻松节奏"
            focus_count = len(skills_list)
        else:  # 中等
            time_multiplier = 1.0
            intensity = "中等强度"
            focus_count = min(3, len(skills_list))
        
        # 选择重点技能
        priority_skills = skills_list[:focus_count]
        
        # 生成补救计划
        remedial_plan = []
        
        for i, skill in enumerate(priority_skills):
            if skill in planner.learning_resources:
                resource = planner.learning_resources[skill]
                base_weeks = int(resource["学习时长"].split("-")[0])
                adjusted_weeks = max(1, int(base_weeks * time_multiplier))
                
                plan_item = {
                    "技能": skill,
                    "补救时长": f"{adjusted_weeks}周",
                    "学习强度": intensity,
                    "重点内容": resource["练习题库"],
                    "补救策略": f"每周重点练习{skill}相关题目，确保基础扎实"
                }
                remedial_plan.append(plan_item)
        
        result = {
            "补救计划类型": "针对性补救",
            "紧急程度": urgency_level,
            "重点技能": priority_skills,
            "详细计划": remedial_plan,
            "执行建议": {
                "总体原则": "抓住重点，逐个突破",
                "时间安排": f"建议{urgency_level}推进，保持学习节奏",
                "效果评估": "每周进行小测验，检验补救效果"
            }
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "补救计划类型": "针对性补救",
            "error": str(e),
            "status": "failed"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # 测试代码
    planner = LearningPathPlanner()
    
    print("🎯 测试学习路径规划...")
    
    # 测试技能分析
    test_skills = {"基础数学": 0.45, "代数运算": 0.35, "几何图形": 0.75, "数学推理": 0.55}
    weak_skills = planner.analyze_weak_skills(test_skills)
    print(f"薄弱技能: {weak_skills}")
    
    # 测试路径生成
    path = planner.generate_learning_path(weak_skills, "视觉型")
    print(f"学习路径: {json.dumps(path, ensure_ascii=False, indent=2)}")
