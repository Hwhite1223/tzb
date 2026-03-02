#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认知诊断多智能体系统 - 智能体定义
基于 CrewAI 框架实现四个专业智能体
"""

import os
from crewai import Agent, LLM
from textwrap import dedent

from edubrain.tools import (
    get_student_profile,
    get_problem_details,
    get_skill_details,
    get_similar_problems,
    get_skill_by_name,
    get_similar_skills_by_id,
    record_interaction,
    build_student_prompt,
    build_problem_prompt,
    build_skill_prompt,
    generate_description,
    embed_text,
    embed_texts,
    analyze_image_phase1,
    get_student_mastery
)


class CognitiveDiagnosisAgents:
    """认知诊断智能体集合"""
    
    def __init__(self):
        """初始化智能体集合"""
        # 从环境变量获取 API 配置
        api_key = os.getenv("SILICONFLOW_API_KEY")
        base_url = os.getenv("SILICON_API_BASE_URL", "https://api.siliconflow.cn/v1")
        
        # 主要语言模型
        self.main_llm = LLM(
            model="openai/Pro/deepseek-ai/DeepSeek-V3",
            api_key=api_key,
            base_url=base_url,
            timeout=120
        )
        
        # 多模态模型
        self.vision_llm = LLM(
            model="openai/Pro/Qwen/Qwen2.5-VL-7B-Instruct",
            api_key=api_key,
            base_url=base_url,
            timeout=180
        )
    
    def data_enhancement_agent(self):
        """数据增强智能体 - 负责收集和丰富学生、题目信息"""
        return Agent(
            role="数据增强智能体",
            backstory=dedent("""
                你是一名专业的教育数据分析师，拥有多年的学生画像构建和题目分析经验。
                你精通动态知识图谱的查询和使用，能够从多个维度收集学生和题目的详细信息。
                你的工作是为后续的诊断分析提供丰富、准确的数据基础。
            """),
            goal=dedent("""
                通过DKG查询、历史数据分析等方式，全面收集和整理学生画像信息、题目详情、
                相关知识点信息等，为认知诊断提供数据支撑。
            """),
            tools=[
                get_student_profile,
                get_problem_details,
                get_skill_details,
                get_similar_problems,
                get_skill_by_name,
                get_similar_skills_by_id,
                record_interaction,
                build_student_prompt,
                build_problem_prompt,
                build_skill_prompt,
                generate_description,
                embed_text,
                embed_texts,
            ],
            allow_delegation=False,
            verbose=True,
            llm=self.main_llm,
            max_iter=3,
            memory=False
        )
    
    def multimodal_analysis_agent(self):
        """多模态分析智能体 - 负责图像内容理解和解析"""
        return Agent(
            role="多模态内容分析师",
            backstory=dedent("""
                你是一名多模态AI智能体，专门负责分析教育场景中的图像内容。
                你能够准确识别数学公式、物理图表、几何图形等学科相关的视觉元素，
                并将其转化为结构化的文本描述，为题目理解提供关键信息。
            """),
            goal=dedent("""
                深入分析题目配图的内容，提取关键的数学、物理、化学等学科元素，
                识别图表、公式、几何图形等重要信息，为认知诊断提供视觉理解支持。
            """),
            tools=[analyze_image_phase1],
            allow_delegation=False,
            verbose=True,
            llm=self.vision_llm,
            max_iter=2,
            memory=False
        )
    
    def cognitive_diagnosis_agent(self):
        """认知诊断智能体 - 核心诊断分析"""
        return Agent(
            role="认知诊断智能体",
            backstory=dedent("""
                你是一名资深的教育心理学智能体和认知科学研究者，专门从事学生认知诊断工作。
                你深刻理解学习过程中的认知规律，能够基于学生的答题数据和行为模式，
                准确识别薄弱知识点，分析可能的错误原因和认知模式。
            """),
            goal=dedent("""
                基于学生的学习数据、答题历史和题目特征，运用认知诊断理论和方法，
                准确识别薄弱知识点，分析可能的错误原因和认知模式。
            """),
            tools=[get_student_mastery],
            allow_delegation=False,
            verbose=True,
            llm=self.main_llm,
            max_iter=3,
            memory=False
        )
    
    def learning_advisor_agent(self):
        """学习建议智能体 - 生成个性化建议和报告"""
        return Agent(
            role="个性化学习顾问",
            backstory=dedent("""
                你是一名经验丰富的教育咨询师和学习规划师，深刻理解不同学习者的需求。
                你擅长将复杂的诊断结果转化为清晰易懂的学习建议，
                为学生和教师提供个性化的学习改进方案。
            """),
            goal=dedent("""
                基于认知诊断结果，生成个性化的学习建议和改进方案。
                提供清晰的诊断报告，包括知识掌握状态、学习建议、练习推荐等，
                帮助学生和教师了解学习状况并制定针对性的学习计划。
            """),
            tools=[get_similar_problems],  # 用于推荐相似题目
            allow_delegation=False,
            verbose=True,
            llm=self.main_llm,
            max_iter=4,
            memory=False
        )
