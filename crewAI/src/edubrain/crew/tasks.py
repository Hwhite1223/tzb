#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认知诊断多智能体系统 - 任务定义
定义四个智能体的具体工作任务
"""

from crewai import Task
from textwrap import dedent


class CognitiveDiagnosisTasks:
    """认知诊断任务集合"""
    
    def __tip_section(self):
        """激励提示"""
        return "如果你完成了高质量的工作，将对学生的学习产生重要帮助！请尽你所能提供准确、有用的分析。"
    
    def data_enhancement_task(self, agent, student_id, problem_id, additional_context=""):
        """数据增强任务"""
        return Task(
            description=dedent(f"""
            请收集和整理以下信息，为认知诊断提供数据基础：
            
            1. 学生信息收集：
               - 查询学生ID {student_id} 的基本画像信息
               - 获取该学生的历史学习记录和表现模式
               - 分析学生的强项和弱项知识点
            
            2. 题目信息收集：
               - 查询题目ID {problem_id} 的详细信息
               - 获取题目所涉及的知识点和技能要求
               - 查找类似题目，了解题目难度和类型特征
            
            3. 知识点信息收集：
               - 获取相关知识点的详细描述
               - 分析知识点之间的依赖关系
               - 收集该知识点的常见学习难点
            
            附加上下文信息：{additional_context}
            
            {self.__tip_section()}
            
            请确保收集的信息全面、准确，为后续分析提供坚实基础。
            如果某些信息暂时无法获取，请明确说明并提供替代方案。
            """),
            expected_output=dedent("""
            输出一份结构化的数据收集报告，包含：
            - 学生画像摘要（ID、历史表现、强弱项等）
            - 题目分析摘要（ID、知识点、难度、类型等）
            - 相关知识点信息（描述、依赖关系、学习难点等）
            - 数据收集状态（成功/失败的查询及原因）
            """),
            agent=agent,
        )
    
    def multimodal_analysis_task(self, agent, problem_id, image_info=None):
        """多模态分析任务"""
        image_prompt = ""
        if image_info:
            image_prompt = f"\n图像信息：{image_info}"
        
        return Task(
            description=dedent(f"""
            请对题目 {problem_id} 的视觉内容进行深入分析：
            
            1. 图像内容识别：
               - 识别图像中的数学公式、符号、图表
               - 分析几何图形、物理示意图、化学结构等
               - 提取图像中的文字和数字信息
            
            2. 学科要素解析：
               - 确定图像所属的学科领域（数学、物理、化学等）
               - 分析图像与题目考点的关联性
               - 识别图像中隐含的解题线索
            
            3. 认知难点分析：
               - 分析图像理解可能存在的认知障碍
               - 识别容易误解的视觉元素
               - 评估图像复杂度对解题的影响
            {image_prompt}
            
            {self.__tip_section()}
            
            请提供详细、准确的图像分析，帮助理解题目的完整信息。
            """),
            expected_output=dedent("""
            输出一份详细的多模态分析报告，包含：
            - 图像内容描述（公式、图表、几何图形等）
            - 学科要素识别（所属领域、考点关联等）
            - 认知难点分析（理解障碍、易错点等）
            - 解题提示（从图像中获得的关键信息）
            """),
            agent=agent,
        )
    
    def cognitive_diagnosis_task(self, agent, student_id, problem_id, enhanced_data, multimodal_data=""):
        """认知诊断核心任务"""
        return Task(
            description=dedent(f"""
            基于收集的数据，对学生 {student_id} 在题目 {problem_id} 上的认知状态进行深入诊断：
            
            1. 知识掌握度分析：
               - 查询学生的知识点掌握矩阵
               - 分析该题目涉及知识点的掌握情况
               - 识别学生的强项和薄弱环节
            
            2. 认知模式分析：
               - 基于历史作答模式分析学生的认知特征
               - 识别常见的错误类型和思维误区
               - 评估学生在该类题目上的表现趋势
            
            3. 答题预测与分析：
               - 预测学生在该题目上的可能表现
               - 分析可能出现的错误原因
               - 评估题目对学生的挑战程度
            
            参考数据：
            增强数据：{enhanced_data}
            多模态数据：{multimodal_data}
            
            {self.__tip_section()}
            
            请运用专业的认知诊断理论，提供科学、准确的诊断结果。
            """),
            expected_output=dedent("""
            输出一份专业的认知诊断报告，包含：
            - 知识掌握状态（各知识点的掌握程度0-1分数）
            - 认知特征分析（学习模式、思维特点等）
            - 答题预测（正确率预估、可能错误类型）
            - 诊断置信度（分析结果的可靠性评估）
            """),
            agent=agent
        )
    
    def learning_advisory_task(self, agent, student_id, problem_id, diagnosis_result):
        """学习建议生成任务"""
        return Task(
            description=dedent(f"""
            基于认知诊断结果，为学生 {student_id} 生成个性化的学习建议和改进方案：
            
            1. 学习状况总结：
               - 总结学生当前的知识掌握状况
               - 突出显示主要的强项和薄弱点
               - 提供清晰易懂的能力画像
            
            2. 个性化学习建议：
               - 针对薄弱知识点提供具体的学习建议
               - 推荐合适的学习方法和策略
               - 提供循序渐进的学习路径
            
            3. 练习推荐：
               - 推荐适合学生当前水平的练习题目
               - 提供不同难度梯度的题目选择
               - 建议重点练习的知识点
            
            4. 学习规划：
               - 制定短期和中期的学习目标
               - 提供学习进度的监控建议
               - 建议定期评估和调整的方法
            
            诊断结果：{diagnosis_result}
            
            {self.__tip_section()}
            
            请提供实用、可操作的学习建议，帮助学生有效提升学习效果。
            """),
            expected_output=dedent("""
            输出一份完整的个性化学习建议报告，包含：
            - 学习状况总结（优势、劣势、整体水平）
            - 具体学习建议（方法、策略、重点内容）
            - 练习推荐（题目类型、难度安排、练习量）
            - 学习规划（目标设定、进度安排、评估方法）
            - 激励建议（如何保持学习动机和信心）
            """),
            agent=agent
        )
