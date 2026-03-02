#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版三工具整合多智能体认知诊断系统
基于验证过的三个整合工具：DKG数据收集、描述生成、嵌入处理
"""

import os
import sys
import json
import time
import asyncio
import argparse
import logging
import requests
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 导入CrewAI并禁用遥测
os.environ["OTEL_SDK_DISABLED"] = "true"

from crewai import Agent, Task, Crew, LLM

# 添加项目路径
project_root = Path(__file__).parent
sys.path.append(str(project_root / "crewAI" / "src"))

# 导入整合工具
from crewAI.src.edubrain.tools.integrated_tools import (
    call_autogen_education_analysis_team,
    process_semantic_embeddings_robust
)
from crewAI.src.edubrain.tools.enhanced_orcdf_model import run_enhanced_orcdf_diagnosis
from crewAI.src.edubrain.tools.learning_path_planning import generate_learning_path
from crewAI.src.edubrain.tools.afm_path_planning import generate_afm_enhanced_learning_path,get_afm_system_info_with_mapping

# 在子进程环境中重定向标准输出和错误到空设备，避免OSError
import sys
import os

def is_subprocess_environment():
    """检测是否在子进程环境中"""
    # 检查是否有环境变量MULTIAGENT_TASK_ID（这是API启动时设置的）
    return "MULTIAGENT_TASK_ID" in os.environ

if is_subprocess_environment():
    # 在子进程环境中，我们仍然需要stdout输出以便API捕获
    # 但要禁用第三方库的详细输出，避免干扰
    import logging
    
    # 设置更严格的日志级别，但不完全禁用
    logging.basicConfig(level=logging.WARNING, format='%(message)s')
    
    # 禁用第三方库的详细输出
    os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
    os.environ["LITELLM_LOG"] = "ERROR"
    os.environ["CREWAI_LOG_LEVEL"] = "WARNING"
    
    # 确保stdout可用
    import sys
    if not hasattr(sys.stdout, 'write') or not callable(sys.stdout.write):
        sys.stdout = sys.__stdout__
    if not hasattr(sys.stderr, 'write') or not callable(sys.stderr.write):
        sys.stderr = sys.__stderr__
        
else:
    # 正常环境中的日志配置
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)


class EnhancedMultiAgentSystem:
    """增强版多智能体系统 - 使用三个整合工具"""
    
    def __init__(self):
        """初始化系统"""
        self.api_key = os.getenv("SILICONFLOW_API_KEY")
        self.api_base = "https://api.siliconflow.cn/v1"
        
        # 生成任务ID用于本地日志
        self.task_id = f"task_{int(time.time())}_{os.getpid()}"
        
        # 创建LLM实例
        self.main_llm = LLM(
            model="deepseek/deepseek-chat",
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com",
            timeout=300,
            temperature=0.1,
            max_retries=3
        )
        
        # 执行日志
        self.execution_log = []
        
        print(f"[INIT] Enhanced Multi-Agent Cognitive Diagnosis System Initialized (Task ID: {self.task_id})")
        print(f"[INFO] API Key Configured: {'Yes' if os.getenv('DEEPSEEK_API_KEY') else 'No'}")
        print(f"[INFO] LLM Model: deepseek-chat")
        
    def log_step(self, step_type: str, agent: str, description: str, details: str = "", 
                 tool_name: str = "", tool_input: str = "", tool_output: str = ""):
        """记录执行步骤（仅本地日志，无网络发送）"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "step_type": step_type,
            "agent": agent,
            "description": description,
            "details": details,
            "tool_name": tool_name,
            "tool_input": tool_input,
            "tool_output": tool_output
        }
        self.execution_log.append(log_entry)
        
        # 打印格式化日志
        try:
            icon = {
                "AGENT_START": "[AGENT]",
                "TOOL_USE": "[TOOL]", 
                "TASK_COMPLETE": "[DONE]",
                "ERROR": "[ERROR]",
                "INFO": "[INFO]"
            }.get(step_type, "[LOG]")
            
            print(f"{icon} [{log_entry['timestamp'][-8:]}] {agent}: {description}", flush=True)
            if details:
                print(f"   [INFO] {details}", flush=True)
            if tool_name:
                print(f"   [TOOL] Tool: {tool_name}", flush=True)
            if tool_input and len(tool_input) < 200:
                print(f"   [INPUT] Input: {tool_input[:100]}...", flush=True)
            if tool_output and len(tool_output) < 200:
                print(f"   [OUTPUT] Output: {tool_output[:100]}...", flush=True)
        except UnicodeEncodeError:
            # 如果遇到编码问题，使用简化版本
            print(f"[{step_type}] {agent}: {description.encode('utf-8', 'ignore').decode('utf-8')}", flush=True)
    
    def create_agents(self) -> List[Agent]:
        """创建新的智能体架构：数据增强智能体、认知诊断智能体、路径规划智能体"""
        
        # 1. 教育信息分析智能体组（基于AutoGen） - 替换数据增强智能体
        education_analysis_team_agent = Agent(
            role="教育分析智能体组",
            goal="调用AutoGen教育分析智能体组，获取student_description、problem_description、skill_description，并进行嵌入处理",
            backstory="""你是教育分析智能体组的协调员，必须调用基于AutoGen的多智能体协作模块。

            你的强制工作流程：
            1. 第一步：必须调用call_autogen_education_analysis_team工具获取多维度分析结果
            2. 第二步：从JSON结果中提取student_description、problem_description、skill_description三个顶级键的内容
            3. 第三步：必须调用process_semantic_embeddings_robust工具进行嵌入处理
            
            重要要求：
            - 你必须实际使用这两个工具，不能跳过或假设结果
            - 专注于多智能体协作的教育信息分析
            - 提取关键描述信息用于后续认知诊断
            - 不涉及多模态功能，专注于文本分析
            - 确保为认知分析提供完整的语义嵌入数据""",
            tools=[call_autogen_education_analysis_team, process_semantic_embeddings_robust],  # AutoGen工具和嵌入处理工具
            llm=self.main_llm,
            verbose=True,
            allow_delegation=False,
            max_iter=2
        )
        
        # 2. 认知诊断智能体 - 基于ORCDF模型和嵌入信息进行增强诊断
        cognitive_diagnosis_agent = Agent(
            role="认知诊断分析师",
            goal="基于ORCDF模型和嵌入信息进行增强认知诊断",
            backstory="""你是认知诊断智能体，精通传统统计模型与现代语义分析技术的结合。
            
            你的任务：
            - 接收来自教育分析智能体组的嵌入数据
            - 使用run_enhanced_orcdf_diagnosis工具进行增强诊断
            - 分析ORCDF预测结果与嵌入相似性的关联性
            - 基于双重证据提供可靠的诊断结论""",
            tools=[run_enhanced_orcdf_diagnosis],
            llm=self.main_llm,
            verbose=True,
            allow_delegation=False,
            max_iter=2
        )
        
        # 3. 学习路径规划智能体 - 基于教育描述和认知诊断结果生成个性化学习路径（移除多模态功能）
        learning_path_agent = Agent(
            role="学习路径规划师",
            goal="基于教育描述和认知诊断结果生成个性化学习路径",
            backstory="""你是学习路径规划智能体，擅长将认知诊断结果转化为可操作的学习计划。
            
            你的专长：
            - 分析学生的认知特征和学习需求
            - 基于诊断结果设计适应性学习路径
            - 考虑学习者的个体差异和学习目标
            - 提供具体的学习活动、资源和评估建议
            
            注意：你的最终学习路径报告应使用中文编写，以确保中文教育工作者和学生的可访问性。""",
            tools=[generate_learning_path, generate_afm_enhanced_learning_path, get_afm_system_info_with_mapping],  # 移除多模态工具
            llm=self.main_llm,
            verbose=True,
            allow_delegation=False,
            max_iter=2
        )
        
        return [education_analysis_team_agent, cognitive_diagnosis_agent, learning_path_agent]
    
    def create_tasks(self, agents: List[Agent], inputs: Dict) -> List[Task]:
        """创建新的任务链：数据增强 → 认知诊断 → 路径规划"""
        
        student_id = inputs['student_id']
        problem_id = inputs['problem_id']
        response_type = "incorrect" if inputs.get('correct') is False else "correct" if inputs.get('correct') is True else "unknown"
        
        # Task 1: 教育信息分析智能体组协作 - 使用AutoGen多智能体系统
        education_analysis_task = Task(
            description=f"""对学生{student_id}在题目{problem_id}上进行教育信息分析。你需要：

            1. 首先调用AutoGen教育分析智能体组工具，传入学生ID为{student_id}和题目ID为{problem_id}，获取多维度教育信息分析结果
            
            2. 然后调用语义嵌入处理工具，传入相同的学生ID和题目ID，生成语义嵌入向量
            
            请确保两个工具都被正确调用。工具调用时只需传入简单的字符串参数，不要使用复杂的JSON格式。""",
            expected_output="包含AutoGen智能体组分析结果和语义嵌入处理结果的完整教育信息分析报告",
            agent=agents[0]
        )
        
        # Task 2: 增强认知诊断
        enhanced_diagnosis_task = Task(
            description=f"""对学生{student_id}在题目{problem_id}上进行增强认知诊断。

            基于前面教育信息分析任务的结果，执行以下步骤：
            
            1. 从前面任务的输出中提取语义嵌入数据（embedding数据）
            2. 调用增强ORCDF诊断工具：run_enhanced_orcdf_diagnosis
            3. 调用时传入参数：
               - student_id: "{student_id}"
               - problem_id: "{problem_id}"  
               - embedding_data_json: 从前面任务结果中提取的完整嵌入数据JSON字符串
               - additional_info: "correct" (学生答题正确性信息)
            
            如果无法从前面任务中提取到嵌入数据，可以只传入student_id和problem_id，工具会自动内部获取数据。""",
            expected_output="JSON格式的增强ORCDF诊断结果",
            agent=agents[1],
            context=[education_analysis_task]  # 依赖教育信息分析任务
        )
        
        # Task 3: 学习路径规划（集成AFM模型和基础工具）
        learning_path_task = Task(
            description=f"""为学生{student_id}生成个性化学习路径，你有两个选择：

        
            使用AFM增强工具generate_afm_enhanced_learning_path  
            - 传入学生ID为{student_id}，题目ID为{problem_id}
            - 利用AFM模型的掌握度预测能力
            - 生成基于机器学习模型的精准学习路径

            
            要求：最终的学习路径报告必须使用中文编写，并且要具体、可操作，避免泛泛而谈。""",
            expected_output="包含中文报告内容的JSON格式综合个性化学习路径结果",
            agent=agents[2],
            context=[education_analysis_task, enhanced_diagnosis_task]  # 依赖前两个任务
        )
        
        return [education_analysis_task, enhanced_diagnosis_task, learning_path_task]
    
    async def run_diagnosis(self, inputs: Dict) -> Dict:
        """运行完整诊断流程"""
        
        print("[START] Starting Enhanced Three-Tool Multi-Agent Cognitive Diagnosis System")
        print("=" * 80)
        
        start_time = time.time()
        
        # Record start
        self.log_step("INFO", "System", f"Starting diagnosis for student {inputs['student_id']}, problem {inputs['problem_id']}")
        
        try:
            # Create agents
            self.log_step("INFO", "System", "Creating new architecture agents: data enhancement, cognitive diagnosis, path planning...")
            agents = self.create_agents()
            
            # Create tasks
            self.log_step("INFO", "System", "Creating three-stage task chain...")
            tasks = self.create_tasks(agents, inputs)
            
            # Create Crew
            self.log_step("INFO", "System", "Assembling multi-agent system...")
            crew = Crew(
                agents=agents,
                tasks=tasks,
                verbose=True,
                process="sequential",
                memory=False,
                max_iter=2  # Limit iterations to prevent loops
            )
            
            # Execute diagnosis
            self.log_step("AGENT_START", "Crew", "Starting new architecture multi-agent collaboration...")
            
            result = crew.kickoff(inputs=inputs)
            
            execution_time = time.time() - start_time
            
            self.log_step("TASK_COMPLETE", "System", f"New architecture diagnosis completed, execution time {execution_time:.2f} seconds")
            
            # Save results
            result_data = {
                "timestamp": datetime.now().isoformat(),
                "inputs": inputs,
                "execution_time": execution_time,
                "execution_log": self.execution_log,
                "diagnosis_result": str(result),
                "status": "success",
                "system_type": "enhanced_autogen_multiagent_architecture",
                "architecture": {
                    "education_analysis": "AutoGen多智能体协作团队 + 语义嵌入处理",
                    "cognitive_diagnosis": "ORCDF + 嵌入增强",
                    "learning_path": "个性化路径规划"
                }
            }
            
            # Save to file
            result_file = f"results/enhanced_autogen_multiagent_{inputs['student_id']}_{inputs['problem_id']}_{int(time.time())}.json"
            os.makedirs("results", exist_ok=True)
            
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, ensure_ascii=False, indent=2)
            
            self.log_step("INFO", "System", f"Results saved to {result_file}")
            
            print("\n" + "="*80)
            print("[DONE] 增强版AutoGen多智能体认知诊断完成")
            print("="*80)
            print(f"Student ID: {inputs['student_id']}")
            print(f"Problem ID: {inputs['problem_id']}")
            print(f"Execution Time: {execution_time:.2f}s")
            print(f"Result File: {result_file}")
            print("-"*80)
            print("📋 诊断结果:")
            print(result)
            print("="*80)
            
            return result_data
            
        except Exception as e:
            self.log_step("ERROR", "System", f"Diagnosis execution failed: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "execution_log": self.execution_log
            }


async def main():
    """主函数"""
    try:
        parser = argparse.ArgumentParser(description="Enhanced Three-Tool Multi-Agent Cognitive Diagnosis System")
        parser.add_argument("--student_id", required=True, help="Student ID")
        parser.add_argument("--problem_id", required=True, help="Problem ID")
        correctness = parser.add_mutually_exclusive_group()
        correctness.add_argument("--correct", action="store_true", help="Answer correct")
        correctness.add_argument("--incorrect", action="store_true", help="Answer incorrect")
        parser.add_argument("--verbose", action="store_true", help="Verbose logging")
        
        args = parser.parse_args()
        
        # Check API key
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            error_msg = "[ERROR] Please set environment variable DEEPSEEK_API_KEY"
            print(error_msg)
            return
        
        # Create system
        try:
            system = EnhancedMultiAgentSystem()
        except Exception as e:
            error_msg = f"[ERROR] System initialization failed: {e}"
            print(error_msg)
            return

        # Parse answer correctness
        correct_value: Optional[bool] = None
        if args.correct:
            correct_value = True
        elif args.incorrect:
            correct_value = False

        # Prepare inputs
        inputs = {
            "student_id": str(args.student_id),
            "problem_id": str(args.problem_id),
            "correct": correct_value,
        }
        
        # Run diagnosis
        result = await system.run_diagnosis(inputs)
        
        # Simple results
        print("\n" + "="*80)
        print("🎉 【增强版多智能体诊断执行总结】")
        print("-" * 40)
        if result.get("status") == "success":
            print(f"✅ 多智能体诊断成功完成  ⏱️ {result['execution_time']:.2f}s")
            print("[TOOL] 工具使用顺序: AutoGen智能体组协作 → 语义嵌入处理 → ORCDF诊断 → 学习路径规划")
        else:
            print(f"[ERROR] 多智能体诊断执行失败: {result.get('error')}")
        
        return result
    
    except Exception as e:
        error_msg = f"[ERROR] 主函数执行失败: {e}"
        print(error_msg)
        import traceback
        print("详细错误信息:")
        traceback.print_exc()
        return {"status": "error", "error": str(e)}


if __name__ == "__main__":
    asyncio.run(main())
