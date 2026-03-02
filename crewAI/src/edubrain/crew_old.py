from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from langchain_openai import ChatOpenAI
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
        # 配置 SiliconFlow API
        import litellm
        
        api_base_url = os.getenv('SILICON_API_BASE_URL', 'https://api.siliconflow.cn/v1')
        api_key = os.getenv('SILICON_API_KEY')
        
        # 设置 LiteLLM 环境变量以使用 SiliconFlow
        os.environ["OPENAI_API_BASE"] = api_base_url
        os.environ["OPENAI_API_KEY"] = api_key
        
        # 配置 LiteLLM 显式设置API基础URL
        litellm.api_base = api_base_url
        litellm.api_key = api_key
        
        # 配置LiteLLM路由器，强制使用SiliconFlow
        from litellm import Router
        model_list = [
            {
                "model_name": "deepseek",
                "litellm_params": {
                    "model": "openai/Pro/deepseek-ai/DeepSeek-V3",
                    "api_base": api_base_url,
                    "api_key": api_key
                }
            },
            {
                "model_name": "qwen-vl", 
                "litellm_params": {
                    "model": "openai/Pro/Qwen/Qwen2.5-VL-7B-Instruct",
                    "api_base": api_base_url,
                    "api_key": api_key
                }
            }
        ]
        self.router = Router(model_list=model_list)
        
        # 配置 embedding 模型
        embedding_model = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')
        # 对于SiliconFlow，不需要添加openai/前缀
        os.environ["OPENAI_EMBEDDING_MODEL"] = embedding_model
        
        # 主要推理模型 - 用于复杂分析和推理
        self.llm_main = ChatOpenAI(
            api_key=api_key,
            base_url=api_base_url,  # 使用 base_url 而不是 openai_api_base
            model="openai/Pro/deepseek-ai/DeepSeek-V3",
            temperature=0.3,
            timeout=60,
            max_retries=3,    # 增加重试次数
            request_timeout=30
        )
        
        # DeepSeek模型 - 用于深度推理和数学分析
        self.llm_deepseek = ChatOpenAI(
            api_key=api_key,
            base_url=api_base_url,  # 使用 base_url 而不是 openai_api_base
            model="openai/deepseek-ai/DeepSeek-V3",
            temperature=0.2,
            timeout=60,
            max_retries=3,    # 增加重试次数
            request_timeout=30
        )
        
        # 多模态模型 - 用于图像分析
        self.llm_vision = ChatOpenAI(
            api_key=api_key,
            base_url=api_base_url,  # 使用 base_url 而不是 openai_api_base
            model="openai/Pro/Qwen/Qwen2.5-VL-7B-Instruct",
            temperature=0.1,
            timeout=60,
            max_retries=3,    # 增加重试次数
            request_timeout=30
        )
        
        # 默认使用主要模型
        self.llm = self.llm_main

    @agent
    def orchestrator_agent(self) -> Agent:
        """中央调度智能体 - 诊断流程的主持者和协调者"""
        return Agent(
            config=self.agents_config['orchestrator_agent'],
            verbose=True,
            memory=True,
            llm=self.llm,
            max_iter=10,
            allow_delegation=True
        )

    @agent  
    def dkg_query_agent(self) -> Agent:
        """DKG查询智能体 - 负责从知识图谱获取基础数据"""
        return Agent(
            config=self.agents_config['dkg_query_agent'],
            tools=[
                get_student_profile,
                get_problem_details,
                get_skill_details,
                get_skill_by_name,  # 新增：支持按名称查询技能
                record_interaction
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
                read_text_file,
                analyze_question_files,
                analyze_image_phase1,
                analyze_image_phase2
            ],
            verbose=True,
            memory=False,
            llm=self.llm_vision,  # 使用专门的视觉模型
            allow_delegation=False
        )

    @agent
    def attribution_agent(self) -> Agent:
        """深度归因智能体 - 负责错误归因和认知分析"""
        return Agent(
            config=self.agents_config['attribution_agent'],
            verbose=True,
            memory=True,
            llm=self.llm_deepseek,  # 使用DeepSeek进行深度分析
            allow_delegation=False
        )

    @agent
    def diagnosis_agent(self) -> Agent:
        """认知诊断智能体 - 负责运行量化诊断模型"""
        return Agent(
            config=self.agents_config['diagnosis_agent'],
            tools=[
                run_cognitive_diagnosis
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
        # 生成官方日志文件名
        from datetime import datetime
        log_filename = f"crewai_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,  # 按顺序执行任务
            verbose=True,
            memory=False,  # 暂时禁用内存功能
            max_rpm=60,  # 限制每分钟请求数
            output_log_file=log_filename,  # 使用官方日志系统
        )
