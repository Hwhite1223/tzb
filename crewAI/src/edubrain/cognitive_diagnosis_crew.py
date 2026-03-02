#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知擎EduBrain认知诊断系统 - 三智能体协同版本
数据增强智能体 + 认知诊断智能体 + 路径规划智能体
使用core_tasks.yaml配置的完整协同诊断系统
"""

import os
import sys
import json
import time
import datetime
from pathlib import Path
from typing import Dict, Any, Optional

# 添加当前目录到路径
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))
sys.path.append(str(current_dir.parent.parent))

# 禁用遥测
os.environ["OTEL_SDK_DISABLED"] = "true"

from crewai import Agent, Task, Crew, LLM
from crewai.tools import tool
import yaml

# 导入工具 - 修正导入路径
from .tools.embedding_tools import (
    get_student_cognitive_embedding, 
    get_problem_embedding, 
    compute_embedding_similarity
)
from .tools.skill_query_tools import (
    search_skill_by_name, 
    get_skill_details_by_id, 
    get_similar_skills_by_name
)
from .tools.orcdf_model import run_orcdf_diagnosis
from .tools.learning_path import generate_learning_path


class EduBrainCognitiveDiagnosisSystem:
    """知擎EduBrain认知诊断系统 - 三智能体协同版本"""
    
    def __init__(self):
        self.config_dir = current_dir / "config"
        self.results_dir = current_dir.parent.parent / "results"
        self.results_dir.mkdir(exist_ok=True)
        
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
        
        # 加载配置
        self.agents_config = self._load_config("agents.yaml")
        self.tasks_config = self._load_config("core_tasks.yaml")
        
        print("🚀 知擎EduBrain认知诊断系统初始化完成")
        print("📋 三智能体协同模式：数据增强 → 认知诊断 → 路径规划")
    
    def _load_config(self, filename: str) -> Dict:
        """加载YAML配置文件"""
        config_path = self.config_dir / filename
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"⚠️ 配置文件加载失败 {filename}: {e}")
            return {}
    
    def _create_agents(self) -> tuple:
        """创建三个核心智能体"""
        
        # 数据增强智能体
        data_enhancement_agent = Agent(
            role=self.agents_config['data_enhancement_agent']['role'],
            goal=self.agents_config['data_enhancement_agent']['goal'], 
            backstory=self.agents_config['data_enhancement_agent']['backstory'],
            tools=[
                get_student_cognitive_embedding,
                get_problem_embedding,
                compute_embedding_similarity,
                search_skill_by_name,
                get_skill_details_by_id
            ],
            llm=self.main_llm,
            verbose=True,
            max_iter=3,
            max_execution_time=300
        )
        
        # 认知诊断智能体
        cognitive_diagnosis_agent = Agent(
            role=self.agents_config['cognitive_diagnosis_agent']['role'],
            goal=self.agents_config['cognitive_diagnosis_agent']['goal'],
            backstory=self.agents_config['cognitive_diagnosis_agent']['backstory'],
            tools=[run_orcdf_diagnosis],
            llm=self.main_llm,
            verbose=True,
            max_iter=3,
            max_execution_time=300
        )
        
        # 路径规划智能体
        path_planning_agent = Agent(
            role=self.agents_config['path_planning_agent']['role'],
            goal=self.agents_config['path_planning_agent']['goal'],
            backstory=self.agents_config['path_planning_agent']['backstory'],
            tools=[generate_learning_path, get_similar_skills_by_name],
            llm=self.main_llm,
            verbose=True,
            max_iter=3,
            max_execution_time=300
        )
        
        return data_enhancement_agent, cognitive_diagnosis_agent, path_planning_agent
    
    def _create_tasks(self, student_id: str, problem_id: str, is_correct: bool) -> tuple:
        """创建任务序列"""
        
        # 数据增强任务
        data_enhancement_task = Task(
            description=self.tasks_config['data_enhancement_task']['description'].format(
                student_id=student_id,
                problem_id=problem_id, 
                is_correct=is_correct
            ),
            expected_output=self.tasks_config['data_enhancement_task']['expected_output'],
            agent=None  # 稍后设置
        )
        
        # 认知诊断任务
        cognitive_diagnosis_task = Task(
            description=self.tasks_config['cognitive_diagnosis_task']['description'],
            expected_output=self.tasks_config['cognitive_diagnosis_task']['expected_output'],
            agent=None,  # 稍后设置
            context=[data_enhancement_task]
        )
        
        # 路径规划任务
        path_planning_task = Task(
            description=self.tasks_config['path_planning_task']['description'],
            expected_output=self.tasks_config['path_planning_task']['expected_output'],
            agent=None,  # 稍后设置
            context=[cognitive_diagnosis_task]
        )
        
        return data_enhancement_task, cognitive_diagnosis_task, path_planning_task
    
    def run_diagnosis(self, student_id: str, problem_id: str, is_correct: bool) -> Dict[str, Any]:
        """运行完整的三智能体协同认知诊断"""
        
        start_time = time.time()
        
        print("=" * 80)
        print("🧠 开始三智能体协同认知诊断")
        print(f"📋 学生ID: {student_id}")
        print(f"📝 题目ID: {problem_id}")
        print(f"✅ 答题结果: {'正确' if is_correct else '错误'}")
        print("=" * 80)
        
        try:
            # 1. 创建智能体
            print("🤖 创建三智能体团队...")
            data_agent, diagnosis_agent, path_agent = self._create_agents()
            
            # 2. 创建任务
            print("📋 构建任务序列...")
            data_task, diagnosis_task, path_task = self._create_tasks(
                student_id, problem_id, is_correct
            )
            
            # 3. 分配智能体到任务
            data_task.agent = data_agent
            diagnosis_task.agent = diagnosis_agent
            path_task.agent = path_agent
            
            # 4. 创建协同团队
            print("🚀 启动三智能体协同诊断...")
            crew = Crew(
                agents=[data_agent, diagnosis_agent, path_agent],
                tasks=[data_task, diagnosis_task, path_task],
                verbose=True
            )
            
            # 5. 执行诊断流程
            result = crew.kickoff()
            
            # 6. 处理结果
            execution_time = time.time() - start_time
            
            # 生成结果文件
            timestamp = int(time.time())
            result_file = self.results_dir / f"edubrain_diagnosis_{student_id}_{problem_id}_{timestamp}.json"
            
            diagnosis_result = {
                "system_info": {
                    "system_name": "知擎EduBrain认知诊断系统",
                    "version": "3-Agent-Collaborative-v1.0",
                    "timestamp": datetime.datetime.now().isoformat(),
                    "execution_time_seconds": execution_time
                },
                "input_data": {
                    "student_id": student_id,
                    "problem_id": problem_id,
                    "is_correct": is_correct
                },
                "agent_outputs": {
                    "data_enhancement": str(data_task.output) if hasattr(data_task, 'output') else "",
                    "cognitive_diagnosis": str(diagnosis_task.output) if hasattr(diagnosis_task, 'output') else "",
                    "path_planning": str(path_task.output) if hasattr(path_task, 'output') else ""
                },
                "final_report": str(result),
                "metadata": {
                    "agents_used": ["数据增强智能体", "认知诊断智能体", "路径规划智能体"],
                    "model_file": str(Path(__file__).parent.parent.parent / "models" / "orcdf_diagnosis_Assist0910_seed0_new.pkl"),
                    "tools_available": True
                }
            }
            
            # 保存结果
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(diagnosis_result, f, ensure_ascii=False, indent=2)
            
            print("=" * 80)
            print("✅ 三智能体协同诊断完成")
            print(f"⏱️ 执行时间: {execution_time:.2f} 秒")
            print(f"📁 结果文件: {result_file}")
            print("=" * 80)
            
            return {
                "status": "success",
                "execution_time": execution_time,
                "result_file": str(result_file),
                "final_report": str(result)
            }
            
        except Exception as e:
            print(f"❌ 诊断过程出错: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "status": "error",
                "error": str(e),
                "execution_time": time.time() - start_time
            }


def diagnose_student_simple(student_id: str, problem_id: str, correctness: int) -> Dict[str, Any]:
    """
    简化的认知诊断接口（仅需要student_id, problem_id, correctness）
    
    Args:
        student_id: 学生ID
        problem_id: 题目ID
        correctness: 答题正确性 (0=错误, 1=正确)
        
    Returns:
        诊断结果和学习建议
    """
    print(f"🔍 简化诊断接口: 学生{student_id}, 题目{problem_id}, 正确性{correctness}")
    
    # 创建系统实例
    system = EduBrainCognitiveDiagnosisSystem()
    
    # 转换为布尔值
    is_correct = bool(correctness)
    
    # 调用完整诊断流程
    result = system.run_diagnosis(
        student_id=student_id,
        problem_id=problem_id,
        is_correct=is_correct
    )
    
    # 添加简化接口标识
    result["interface_type"] = "simplified"
    result["input_correctness"] = correctness
    
    return result


def main():
    """主函数 - 演示三智能体协同诊断"""
    
    # 创建系统实例
    system = EduBrainCognitiveDiagnosisSystem()
    
    # 测试案例
    test_cases = [
        {
            "student_id": "73963",
            "problem_id": "83", 
            "is_correct": True,
            "description": "学生73963答对题目83"
        },
        {
            "student_id": "12345",
            "problem_id": "67",
            "is_correct": False,
            "description": "学生12345答错题目67"
        }
    ]
    
    print("🧪 开始测试三智能体协同认知诊断系统")
    print("=" * 80)
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n🔬 测试案例 {i}: {case['description']}")
        
        result = system.run_diagnosis(
            student_id=case['student_id'],
            problem_id=case['problem_id'],
            is_correct=case['is_correct']
        )
        
        if result['status'] == 'success':
            print(f"✅ 案例 {i} 诊断成功")
        else:
            print(f"❌ 案例 {i} 诊断失败: {result.get('error', '未知错误')}")
        
        print("-" * 40)
    
    print("\n🎉 所有测试完成！")
    
    # 测试简化接口
    print("\n🧪 测试简化诊断接口...")
    simple_result = diagnose_student_simple("student_999", "problem_888", 0)
    print(f"� 简化接口结果状态: {simple_result.get('status', '未知')}")


if __name__ == "__main__":
    main()