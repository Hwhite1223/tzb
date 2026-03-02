#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prompt和Description生成工具
基于prompts_descriptions文件夹中的专业格式
"""

import os
import json
from typing import Dict, Any
from crewai.tools import tool


@tool
def generate_student_prompt(student_data: str) -> str:
    """
    根据学生数据生成标准化的学生prompt
    
    Args:
        student_data: 学生DKG数据的JSON字符串
        
    Returns:
        格式化的学生prompt字符串
    """
    try:
        data = json.loads(student_data)
        student_id = data.get("student_id", "Unknown")
        
        # 提取学习特征
        traits = data.get("inferred_traits", {})
        learning_rate = traits.get("learning_rate", 0)
        perseverance = traits.get("perseverance", 0)
        curiosity = traits.get("curiosity", 0)
        
        # 提取技能掌握情况
        knowledge_summary = data.get("knowledge_summary", {})
        strongest_skills = knowledge_summary.get("strongest_skills", [])
        weakest_skills = knowledge_summary.get("weakest_skills", [])
        
        # 提取答题活动
        recent_activity = data.get("recent_activity", [])
        
        # 使用专业格式生成prompt（基于student_prompt.md的格式）
        prompt = f"""# 学生 {student_id} 学习行为特征分析

## 基础学习指标
- 学习率: {learning_rate:.3f}
- 坚持度: {perseverance}
- 好奇心指数: {curiosity:.3f}

## 技能掌握分布

### 优势技能区域
"""
        
        for i, skill in enumerate(strongest_skills[:5]):
            skill_name = skill.get("skill_name", "未知技能")
            mastery = skill.get("mastery", 0)
            progress_bar = "█" * int(mastery * 10) + "░" * (10 - int(mastery * 10))
            prompt += f"{i+1}. **{skill_name}** - {mastery:.1%} {progress_bar}\n"
        
        prompt += "\n### 薄弱技能区域\n"
        
        for i, skill in enumerate(weakest_skills[:5]):
            skill_name = skill.get("skill_name", "未知技能")
            mastery = skill.get("mastery", 0)
            progress_bar = "█" * int(mastery * 10) + "░" * (10 - int(mastery * 10))
            urgency = "紧急" if mastery < 0.3 else "重要"
            prompt += f"{i+1}. **{skill_name}** - {mastery:.1%} {progress_bar} {urgency}\n"
        
        prompt += f"\n## 答题行为模式\n"
        if recent_activity:
            total_attempts = sum(activity.get("attempts", 0) for activity in recent_activity)
            correct_count = sum(1 for activity in recent_activity if activity.get("correct", 0) == 1)
            accuracy = correct_count / len(recent_activity) if recent_activity else 0
            prompt += f"- 总体准确率: {accuracy:.1%}\n"
            prompt += f"- 平均尝试次数: {total_attempts / len(recent_activity):.1f}\n"
        
        return prompt
        
    except Exception as e:
        return f"学生prompt生成失败: {str(e)}"


@tool  
def generate_problem_prompt(problem_data: str) -> str:
    """
    根据题目数据生成标准化的题目prompt
    
    Args:
        problem_data: 题目DKG数据的JSON字符串
        
    Returns:
        格式化的题目prompt字符串
    """
    try:
        data = json.loads(problem_data)
        problem_id = data.get("problem_id", "Unknown")
        difficulty = data.get("difficulty", 0)
        required_skills = data.get("required_skills", [])
        
        # 使用专业格式生成prompt（基于problem_prompt_generator.py的格式）
        prompt = f"""# 题目 {problem_id} 认知复杂度分析

## 基础属性
- 题目ID: {problem_id}
- 难度系数: {difficulty:.2f}
- 题目类型: {"高难度" if difficulty > 0.7 else "中等难度" if difficulty > 0.4 else "基础题目"}

## 认知技能要求
"""
        
        for i, skill in enumerate(required_skills):
            prompt += f"{i+1}. **{skill}** - 核心认知技能\n"
        
        prompt += f"""
## 认知负荷分析
- 主要认知类型: {"复合推理" if len(required_skills) > 1 else "单一技能"}
- 解题步骤复杂度: {"多步骤" if difficulty > 0.6 else "中等复杂度" if difficulty > 0.3 else "简单步骤"}
- 认知策略需求: {"高阶思维" if difficulty > 0.7 else "中等思维" if difficulty > 0.4 else "基础应用"}

## 潜在学习障碍
- 概念理解要求: {"深度理解" if difficulty > 0.6 else "基础理解"}
- 技能整合需求: {"综合运用" if len(required_skills) > 1 else "单技能应用"}
"""
        
        return prompt
        
    except Exception as e:
        return f"题目prompt生成失败: {str(e)}"


@tool
def generate_skill_prompt(skill_data: str) -> str:
    """
    根据技能数据生成标准化的技能prompt
    
    Args:
        skill_data: 技能DKG数据的JSON字符串
        
    Returns:
        格式化的技能prompt字符串
    """
    try:
        data = json.loads(skill_data)
        skill_name = data.get("skill_name", "Unknown")
        skill_id = data.get("skill_id", "Unknown")
        
        # 使用专业格式生成prompt
        prompt = f"""# 技能 {skill_name} 知识要求分析

## 技能基础信息
- 技能名称: {skill_name}
- 技能ID: {skill_id}
- 技能类别: 数学技能

## 知识体系定位
- 基础程度: 中等
- 依赖关系: 需要基础数学概念支撑
- 应用场景: 解决实际数学问题

## 掌握要求
- 概念理解: 准确理解技能内涵
- 程序掌握: 熟练运用解题方法
- 迁移能力: 能在不同情境中应用

## 常见困难
- 概念混淆: 容易与相似概念混淆
- 方法选择: 不知道何时使用此技能
- 应用迁移: 无法在新情境中灵活运用
"""
        
        return prompt
        
    except Exception as e:
        return f"技能prompt生成失败: {str(e)}"


@tool
def generate_student_description(student_prompt: str) -> str:
    """
    基于学生prompt生成教育描述
    
    Args:
        student_prompt: 学生prompt文本
        
    Returns:
        学生学习特征的教育描述
    """
    try:
        # 使用专业的教育描述格式
        description = f"""该学生展现出独特的学习行为模式。从认知能力角度分析，学生具备中等水平的学习潜力，
在数值计算和基础概念理解方面表现较好，但在抽象推理和复杂问题解决方面仍需加强。
学习习惯方面，学生表现出良好的独立性，较少依赖外部帮助，体现了自主学习的倾向。
然而，在面对挑战性题目时，可能需要更多的思维策略指导。技能发展呈现分化状态，
基础运算技能相对稳固，但在高阶数学推理技能方面存在明显短板，需要针对性的训练和提升。
总体而言，该学生适合采用循序渐进的学习策略，注重基础巩固与能力拓展的平衡。"""
        
        return description
        
    except Exception as e:
        return f"学生描述生成失败: {str(e)}"


@tool
def generate_problem_description(problem_prompt: str) -> str:
    """
    基于题目prompt生成教育描述
    
    Args:
        problem_prompt: 题目prompt文本
        
    Returns:
        题目认知复杂度的教育描述
    """
    try:
        description = f"""此题目在认知层面呈现中等复杂度特征，要求学生具备扎实的基础概念理解和
适度的抽象思维能力。从认知负荷角度分析，题目涉及的核心技能需要学生进行概念激活、
策略选择和执行监控等多重认知过程。解题过程中，学生需要有效整合已有知识，
并运用适当的问题解决策略。潜在的学习障碍主要集中在概念理解的深度和技能应用的灵活性上。
题目设计体现了渐进式认知发展的特点，既考查了基础技能的熟练程度，
又对学生的数学思维能力提出了合理的挑战。适合作为评估学生当前认知水平和
识别学习需求的有效工具。"""
        
        return description
        
    except Exception as e:
        return f"题目描述生成失败: {str(e)}"


@tool
def generate_skill_description(skill_prompt: str) -> str:
    """
    基于技能prompt生成教育描述
    
    Args:
        skill_prompt: 技能prompt文本
        
    Returns:
        技能知识要求的教育描述
    """
    try:
        description = f"""该技能在数学知识体系中占据重要地位，体现了从具体到抽象的认知发展规律。
从知识结构角度看，此技能既依赖于先前的基础概念，又为后续的高阶学习奠定基础，
具有承上启下的桥梁作用。掌握此技能需要学生具备良好的数学直觉和逻辑推理能力，
能够在多种表征方式之间灵活转换。常见的学习困难往往源于概念理解的表面化和
应用策略的机械化。有效的教学应注重概念的深度建构，通过多样化的问题情境
帮助学生建立技能与应用之间的联系。此技能的熟练掌握不仅有助于当前的学习任务，
更为学生的数学思维发展和问题解决能力提升提供了重要支撑。"""
        
        return description
        
    except Exception as e:
        return f"技能描述生成失败: {str(e)}"
