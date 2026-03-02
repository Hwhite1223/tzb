from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from langchain_openai import ChatOpenAI
import os

# 导入工具函数
from .tools import (
    get_student_profile,
    get_problem_details,
    get_skill_details,
    analyze_image_phase1,
    analyze_image_phase2,
    run_cognitive_diagnosis
)

# 创建工具装饰器，将函数转换为crewAI工具
from crewai.tools import tool

@tool("获取学生档案")
def get_student_profile_tool(student_id: int) -> str:
    """根据学生ID获取学生的详细档案信息"""
    return get_student_profile(student_id)

@tool("获取题目详情")
def get_problem_details_tool(problem_id: int) -> str:
    """根据题目ID获取题目的详细信息"""
    return get_problem_details(problem_id)

@tool("获取技能详情")
def get_skill_details_tool(skill_id: int) -> str:
    """根据技能ID获取技能的详细信息"""
    return get_skill_details(skill_id)

@tool("图像客观描述")
def analyze_image_phase1_tool(image_path: str) -> str:
    """对图像进行客观详细的描述，不进行任何推理或解释"""
    return analyze_image_phase1(image_path)

@tool("图像深度分析")
def analyze_image_phase2_tool(problem_text: str, image_description: str) -> str:
    """结合题目文本对图像进行深度分析，识别知识技能点"""
    return analyze_image_phase2(problem_text, image_description)

@tool("运行认知诊断模型")
def run_cognitive_diagnosis_tool(student_data: str, problem_data: str, multimodal_data: str = "") -> str:
    """使用神经认知诊断模型对学生进行量化诊断分析"""
    return run_cognitive_diagnosis(student_data, problem_data, multimodal_data)

@CrewBase
class EduBrainDiagnosisCrew():
    """知擎EduBrain认知诊断智能体团队"""

    agents: List[BaseAgent]
    tasks: List[Task]

    def __init__(self):
        super().__init__()
        # 配置LLM - 使用SiliconFlow API
        self.llm = ChatOpenAI(
            base_url=os.getenv('OPENAI_API_BASE_URL'),
            api_key=os.getenv('OPENAI_API_KEY'),
            model=os.getenv('OPENAI_MODEL_NAME', 'deepseek-ai/DeepSeek-V3'),
            temperature=0.3
        )

    @agent
    def orchestrator_agent(self) -> Agent:
        """中央调度智能体 - 诊断流程的主持者和协调者"""
        return Agent(
            config=self.agents_config['orchestrator_agent'],
            verbose=True,
            memory=True,
            llm=self.llm,
            max_iter=50,
            allow_delegation=True
        )

    @agent  
    def dkg_query_agent(self) -> Agent:
        """DKG查询智能体 - 负责从知识图谱获取基础数据"""
        return Agent(
            config=self.agents_config['dkg_query_agent'],
            tools=[
                get_student_profile_tool,
                get_problem_details_tool,
                get_skill_details_tool
            ],
            verbose=True,
            memory=False,
            llm=self.llm,
            allow_delegation=False
        )

    @agent
    def multimodal_agent(self) -> Agent:
        """多模态分析智能体 - 负责图像分析和多模态理解"""
        return Agent(
            config=self.agents_config['multimodal_agent'],
            tools=[
                analyze_image_phase1_tool,
                analyze_image_phase2_tool
            ],
            verbose=True,
            memory=False,
            llm=self.llm,
            allow_delegation=False
        )

    @agent
    def attribution_agent(self) -> Agent:
        """深度归因智能体 - 负责错误归因和认知分析"""
        return Agent(
            config=self.agents_config['attribution_agent'],
            verbose=True,
            memory=True,
            llm=self.llm,
            allow_delegation=False
        )

    @agent
    def diagnosis_agent(self) -> Agent:
        """认知诊断智能体 - 负责运行量化诊断模型"""
        return Agent(
            config=self.agents_config['diagnosis_agent'],
            tools=[
                run_cognitive_diagnosis_tool
            ],
            verbose=True,
            memory=False,
            llm=self.llm,
            allow_delegation=False
        )

    @task
    def orchestration_task(self) -> Task:
        """主要的协调任务 - 由调度智能体管理整个诊断流程"""
        return Task(
            config=self.tasks_config['orchestration_task'],
            agent=self.orchestrator_agent(),
            # 这个任务会依次调用其他任务
        )

    @task
    def dkg_query_task(self) -> Task:
        """DKG数据查询任务"""
        return Task(
            config=self.tasks_config['dkg_query_task'],
            agent=self.dkg_query_agent(),
        )

    @task
    def multimodal_analysis_task(self) -> Task:
        """多模态分析任务"""
        return Task(
            config=self.tasks_config['multimodal_analysis_task'],
            agent=self.multimodal_agent(),
            context=[self.dkg_query_task()]  # 依赖DKG查询结果
        )

    @task
    def attribution_analysis_task(self) -> Task:
        """归因分析任务"""
        return Task(
            config=self.tasks_config['attribution_analysis_task'],
            agent=self.attribution_agent(),
            context=[self.dkg_query_task(), self.multimodal_analysis_task()]  # 依赖前面的分析
        )

    @task
    def cognitive_diagnosis_task(self) -> Task:
        """认知诊断任务"""
        return Task(
            config=self.tasks_config['cognitive_diagnosis_task'],
            agent=self.diagnosis_agent(),
            context=[self.dkg_query_task(), self.attribution_analysis_task()],  # 依赖所有前面的分析
            output_file='diagnosis_report.json'
        )

    @crew
    def crew(self) -> Crew:
        """创建智能体团队"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,  # 按顺序执行任务
            verbose=True,
            memory=True,
            max_rpm=50,  # 限制每分钟请求数
            embedder={
                "provider": "openai",
                "config": {
                    "model": "text-embedding-3-small",
                    "base_url": os.getenv('OPENAI_API_BASE_URL'),
                    "api_key": os.getenv('OPENAI_API_KEY')
                }
            }
        )
