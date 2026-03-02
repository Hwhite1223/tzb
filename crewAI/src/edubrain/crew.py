from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
import os

# 导入已经用@tool装饰的工具函数
from .tools import (
    get_student_profile,
    get_problem_details,
    get_skill_details,
    get_skill_by_name,  # 新增：根据名称查询技能
    record_interaction,
    analyze_image_phase1,
    analyze_image_phase2,
    read_text_file,
    analyze_question_files,
    run_cognitive_diagnosis
)

@CrewBase
class EduBrainDiagnosisCrew():
    """知擎EduBrain认知诊断智能体团队"""

    agents: List[BaseAgent]
    tasks: List[Task]

    def __init__(self):
        super().__init__()
        
        # 配置LLM - 使用正确的CrewAI方式
        api_key = os.getenv('SILICONFLOW_API_KEY')
        api_base_url = os.getenv('SILICON_API_BASE_URL', 'https://api.siliconflow.cn/v1')
        
        # 主要语言模型
        self.main_llm = LLM(
            model="openai/Pro/deepseek-ai/DeepSeek-V3",
            api_key=api_key,
            base_url=api_base_url,
            timeout=60
        )
        
        # 深度推理模型
        self.deepseek_llm = LLM(
            model="openai/Pro/deepseek-ai/DeepSeek-V3",
            api_key=api_key,
            base_url=api_base_url,
            timeout=60
        )
        
        # 多模态模型 - 用于图像分析
        self.vision_llm = LLM(
            model="openai/Pro/Qwen/Qwen2.5-VL-7B-Instruct",
            api_key=api_key,
            base_url=api_base_url,
            timeout=90
        )
        
    @agent
    def data_enhancement_agent(self) -> Agent:
        """数据增强智能体Agent"""
        return Agent(
            config=self.agents_config['data_enhancement_agent'],
            tools=[
                get_student_profile,
                get_problem_details,
                get_skill_details,
                get_skill_by_name,
                record_interaction
            ],
            llm=self.main_llm,
            allow_delegation=False,
            verbose=True
        )

    @agent 
    def multimodal_analysis_agent(self) -> Agent:
        """多模态分析智能体Agent"""
        return Agent(
            config=self.agents_config['multimodal_analysis_agent'],
            tools=[
                analyze_image_phase1,
                analyze_image_phase2,
                read_text_file,
                analyze_question_files
            ],
            llm=self.vision_llm,
            allow_delegation=False,
            verbose=True
        )

    @agent
    def cognitive_analysis_agent(self) -> Agent:
        """认知分析智能体Agent"""
        return Agent(
            config=self.agents_config['cognitive_analysis_agent'],
            tools=[
                run_cognitive_diagnosis,
                get_skill_details,
                get_skill_by_name
            ],
            llm=self.deepseek_llm,
            allow_delegation=False,
            verbose=True
        )

    @agent
    def diagnostic_reasoning_agent(self) -> Agent:
        """诊断推理智能体Agent"""
        return Agent(
            config=self.agents_config['diagnostic_reasoning_agent'],
            tools=[],  # 纯推理，不需要工具
            llm=self.deepseek_llm,
            allow_delegation=False,
            verbose=True
        )

    @task
    def data_enhancement_task(self) -> Task:
        """数据增强任务"""
        return Task(
            config=self.tasks_config['data_enhancement_task'],
            agent=self.data_enhancement_agent()
        )

    @task
    def multimodal_analysis_task(self) -> Task:
        """多模态分析任务"""
        return Task(
            config=self.tasks_config['multimodal_analysis_task'],
            agent=self.multimodal_analysis_agent()
        )

    @task
    def cognitive_analysis_task(self) -> Task:
        """认知分析任务"""
        return Task(
            config=self.tasks_config['cognitive_analysis_task'],
            agent=self.cognitive_analysis_agent()
        )

    @task
    def diagnostic_reasoning_task(self) -> Task:
        """诊断推理任务"""
        return Task(
            config=self.tasks_config['diagnostic_reasoning_task'],
            agent=self.diagnostic_reasoning_agent()
        )

    @crew
    def crew(self) -> Crew:
        """创建认知诊断智能体团队"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            memory=False,
            cache=False,
            max_rpm=100,
            share_crew=False,
            planning=False,
        )
