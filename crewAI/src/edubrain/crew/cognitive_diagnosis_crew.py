#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认知诊断多智能体系统 - 主协调类
整合四个智能体，实现端到端的认知诊断流程
"""

import os
import json
import logging
from typing import Dict, Optional, Any
from crewai import Crew, Process
from datetime import datetime

from .agents import CognitiveDiagnosisAgents
from .tasks import CognitiveDiagnosisTasks

logger = logging.getLogger(__name__)


class CognitiveDiagnosisCrew:
    """认知诊断多智能体协调系统"""
    
    def __init__(self, enable_multimodal: bool = True, verbose: bool = True):
        """
        初始化认知诊断系统
        
        Args:
            enable_multimodal: 是否启用多模态分析
            verbose: 是否显示详细日志
        """
        self.enable_multimodal = enable_multimodal
        self.verbose = verbose
        
        # 初始化智能体和任务
        self.agents = CognitiveDiagnosisAgents()
        self.tasks = CognitiveDiagnosisTasks()
        
        logger.info(f"认知诊断系统初始化完成，多模态分析: {'启用' if enable_multimodal else '禁用'}")
    
    def diagnose_student(
        self, 
        student_id: str, 
        problem_id: str, 
        image_path: Optional[str] = None,
        additional_context: str = ""
    ) -> Dict[str, Any]:
        """
        执行学生认知诊断
        
        Args:
            student_id: 学生ID
            problem_id: 题目ID  
            image_path: 题目配图路径（可选）
            additional_context: 额外上下文信息
            
        Returns:
            诊断结果字典
        """
        start_time = datetime.now()
        
        try:
            # 第1步：数据增强
            logger.info(f"开始为学生 {student_id} 和题目 {problem_id} 进行认知诊断")
            
            # 创建智能体
            data_agent = self.agents.data_enhancement_agent()
            diagnosis_agent = self.agents.cognitive_diagnosis_agent()
            advisor_agent = self.agents.learning_advisor_agent()
            
            # 创建任务列表
            tasks = []
            agents = [data_agent]
            
            # 数据增强任务
            data_task = self.tasks.data_enhancement_task(
                data_agent, student_id, problem_id, additional_context
            )
            tasks.append(data_task)
            
            # 多模态分析任务（如果启用且有图片）
            multimodal_task = None
            if self.enable_multimodal and image_path:
                multimodal_agent = self.agents.multimodal_analysis_agent()
                agents.append(multimodal_agent)
                
                multimodal_task = self.tasks.multimodal_analysis_task(
                    multimodal_agent, problem_id, image_path
                )
                tasks.append(multimodal_task)
            
            # 认知诊断任务
            agents.append(diagnosis_agent)
            diagnosis_task = self.tasks.cognitive_diagnosis_task(
                diagnosis_agent, student_id, problem_id, 
                enhanced_data="待数据增强任务完成",
                multimodal_data="待多模态分析完成" if multimodal_task else ""
            )
            tasks.append(diagnosis_task)
            
            # 学习建议任务
            agents.append(advisor_agent)
            advisory_task = self.tasks.learning_advisory_task(
                advisor_agent, student_id, problem_id,
                diagnosis_result="待认知诊断完成"
            )
            tasks.append(advisory_task)
            
            # 创建并执行 Crew
            crew = Crew(
                agents=agents,
                tasks=tasks,
                verbose=self.verbose,
                process=Process.sequential,  # 顺序执行，确保依赖关系
                memory=True,
                max_rpm=10,  # 控制请求频率
            )
            
            logger.info("开始执行多智能体协作诊断...")
            result = crew.kickoff()
            
            # 处理结果
            execution_time = (datetime.now() - start_time).total_seconds()
            
            diagnosis_report = {
                "student_id": student_id,
                "problem_id": problem_id,
                "image_path": image_path,
                "additional_context": additional_context,
                "execution_time": execution_time,
                "timestamp": datetime.now().isoformat(),
                "multimodal_enabled": self.enable_multimodal,
                "crew_result": str(result),
                "status": "success"
            }
            
            logger.info(f"认知诊断完成，耗时 {execution_time:.2f} 秒")
            return diagnosis_report
            
        except Exception as e:
            import traceback
            logger.error(f"认知诊断过程中出现错误: {str(e)}")
            logger.error(f"错误堆栈: {traceback.format_exc()}")
            
            execution_time = (datetime.now() - start_time).total_seconds()
            error_report = {
                "student_id": student_id,
                "problem_id": problem_id,
                "image_path": image_path,
                "execution_time": execution_time,
                "timestamp": datetime.now().isoformat(),
                "status": "error",
                "error_message": str(e),
                "error_type": type(e).__name__,
                "error_traceback": traceback.format_exc()
            }
            
            return error_report
    
    def batch_diagnose(self, diagnose_requests: list) -> Dict[str, Any]:
        """
        批量执行认知诊断
        
        Args:
            diagnose_requests: 诊断请求列表，每个元素包含 student_id, problem_id 等
            
        Returns:
            批量诊断结果
        """
        batch_start = datetime.now()
        results = []
        
        logger.info(f"开始批量诊断，共 {len(diagnose_requests)} 个请求")
        
        for i, request in enumerate(diagnose_requests, 1):
            logger.info(f"处理第 {i}/{len(diagnose_requests)} 个诊断请求")
            
            result = self.diagnose_student(
                student_id=request.get("student_id"),
                problem_id=request.get("problem_id"),
                image_path=request.get("image_path"),
                additional_context=request.get("additional_context", "")
            )
            
            results.append(result)
        
        batch_time = (datetime.now() - batch_start).total_seconds()
        
        batch_report = {
            "batch_size": len(diagnose_requests),
            "execution_time": batch_time,
            "timestamp": datetime.now().isoformat(),
            "success_count": len([r for r in results if r["status"] == "success"]),
            "error_count": len([r for r in results if r["status"] == "error"]),
            "results": results
        }
        
        logger.info(f"批量诊断完成，总耗时 {batch_time:.2f} 秒")
        return batch_report
    
    def save_diagnosis_report(self, diagnosis_result: Dict[str, Any], output_path: str):
        """
        保存诊断报告到文件
        
        Args:
            diagnosis_result: 诊断结果
            output_path: 输出文件路径
        """
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(diagnosis_result, f, ensure_ascii=False, indent=2)
            
            logger.info(f"诊断报告已保存到: {output_path}")
            
        except Exception as e:
            logger.error(f"保存诊断报告失败: {str(e)}")
            raise


# 便捷函数
def quick_diagnose(student_id: str, problem_id: str, image_path: Optional[str] = None) -> Dict[str, Any]:
    """
    快速诊断函数
    
    Args:
        student_id: 学生ID
        problem_id: 题目ID
        image_path: 图片路径（可选）
        
    Returns:
        诊断结果
    """
    crew = CognitiveDiagnosisCrew(enable_multimodal=bool(image_path))
    return crew.diagnose_student(student_id, problem_id, image_path)


if __name__ == "__main__":
    # 测试用例
    logging.basicConfig(level=logging.INFO)
    
    # 创建诊断系统
    diagnosis_crew = CognitiveDiagnosisCrew(verbose=True)
    
    # 执行测试诊断
    result = diagnosis_crew.diagnose_student(
        student_id="1", 
        problem_id="100",
        image_path="1.png",
        additional_context="这是一个测试案例"
    )
    
    print("\n" + "="*50)
    print("认知诊断结果:")
    print("="*50)
    print(json.dumps(result, ensure_ascii=False, indent=2))
