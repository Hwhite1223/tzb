#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoGen教育信息分析智能体组调用工具
基于autogenstudio.teammanager实现多智能体协作
"""

import os
import sys
import json
import asyncio
import concurrent.futures
import threading
import logging
from pathlib import Path
from typing import Dict, Any

# 设置系统编码为GBK
os.environ['PYTHONIOENCODING'] = 'gbk'

# 禁用AutoGen的详细日志输出
logging.getLogger("autogen_core").setLevel(logging.WARNING)
logging.getLogger("autogen_agentchat").setLevel(logging.WARNING)  
logging.getLogger("autogen_ext").setLevel(logging.WARNING)

# 添加AutoGen目录到路径
project_root = Path(__file__).parent.parent.parent.parent.parent
auto_path = project_root / "AutoGen"
sys.path.append(str(auto_path))

try:
    from autogenstudio.teammanager import TeamManager
except ImportError:
    print("警告: 无法导入autogenstudio.teammanager，请确保已安装autogenstudio")
    TeamManager = None

# 导入对话提取器
from .dialogue_extractor import DialogueExtractor


def call_autogen_education_analysis_team(student_id: str, problem_id: str) -> str:
    """
    调用AutoGen教育信息分析智能体组进行多维度教育分析
    
    This tool calls the AutoGen education analysis expert team to perform comprehensive
    multidimensional analysis on student learning interactions.
    
    Args:
        student_id: The ID of the student to analyze
        problem_id: The ID of the problem/question to analyze
        
    Returns:
        JSON string containing comprehensive analysis results with student_description,
        problem_description, and skill_description fields
    """
    try:
        if TeamManager is None:
            return json.dumps({
                "status": "error",
                "message": "AutoGen TeamManager未正确安装或导入失败",
                "student_description": f"学生{student_id}的基础信息分析",
                "problem_description": f"题目{problem_id}的基础内容分析", 
                "skill_description": "相关技能的基础特征分析"
            }, ensure_ascii=False, indent=2)
        
        print("开始初始化AutoGen TeamManager...")
        
        # 初始化TeamManager
        tm = TeamManager()
        
        # 构建任务提示 - 要求明确的JSON输出格式
        task_prompt = f"""请各位智能体对学生ID "{student_id}" 在题目ID "{problem_id}" 上的学习交互进行一次完整的多维度分析。

请按照以下格式输出最终的JSON结果：
{{
  "student_description": "学生{student_id}的详细学习特征和认知能力分析",
  "problem_description": "题目{problem_id}的知识点、难度和教育价值分析", 
  "skill_description": "相关技能的掌握情况和学习路径建议"
}}

每位智能体请从自己的专业角度进行分析，最后汇总成统一的JSON格式。"""
        
        # 配置文件路径 - 使用原始team.json
        config_path = str(auto_path / "team.json")
        
        if not os.path.exists(config_path):
            return json.dumps({
                "status": "error", 
                "message": f"AutoGen配置文件不存在: {config_path}",
                "student_description": f"学生{student_id}的基础信息分析",
                "problem_description": f"题目{problem_id}的基础内容分析",
                "skill_description": "相关技能的基础特征分析"
            }, ensure_ascii=False, indent=2)
        
        # 运行异步任务
        async def run_analysis():
            try:
                result_stream = await tm.run(task=task_prompt, team_config=config_path)
                return result_stream
            except Exception as e:
                return f"AutoGen执行错误: {str(e)}"
        
        # 执行分析 - 在新线程中创建新的事件循环
        def run_in_new_loop():
            new_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(new_loop)
            try:
                return new_loop.run_until_complete(run_analysis())
            finally:
                new_loop.close()
        
        print("开始执行AutoGen任务...")
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(run_in_new_loop)
            result = future.result(timeout=300)  # 增加到300秒超时

        print(f"tm.run执行完成，结果类型: {type(result)}")
        
        # 处理结果
        if isinstance(result, str) and result.startswith("AutoGen执行错误:"):
            return json.dumps({
                "status": "error",
                "message": result,
                "student_description": f"学生{student_id}的基础信息分析",
                "problem_description": f"题目{problem_id}的基础内容分析",
                "skill_description": "相关技能的基础特征分析"
            }, ensure_ascii=False, indent=2)
        
        # 使用DialogueExtractor来提取智能体分析结果
        extractor = DialogueExtractor()
        
        # 处理TeamResult类型的返回值，提取messages
        if hasattr(result, 'task_result') and hasattr(result.task_result, 'messages'):
            messages = result.task_result.messages
            print(f"提取到 {len(messages)} 条消息")
            
            # 转换消息格式为DialogueExtractor期望的格式
            formatted_messages = []
            for msg in messages:
                if hasattr(msg, 'content') and hasattr(msg, 'source'):
                    formatted_messages.append({
                        'source': msg.source,
                        'content': msg.content,
                        'type': getattr(msg, 'type', 'TextMessage')
                    })
            
            # 使用DialogueExtractor提取最终报告
            extraction_result = extractor.extract_final_report(formatted_messages)
            
            if extraction_result.get("status") in ["success", "fallback_success"]:
                # 成功提取到描述信息
                return json.dumps({
                    "status": "success",
                    "message": extraction_result.get("message", "AutoGen教育信息分析智能体组协作完成"),
                    "student_description": extraction_result.get("student_description"),
                    "problem_description": extraction_result.get("problem_description"), 
                    "skill_description": extraction_result.get("skill_description"),
                    "autogen_raw_result": str(result)[:300] + "..." if len(str(result)) > 300 else str(result)
                }, ensure_ascii=False, indent=2)
            else:
                # 提取失败，返回错误信息和原始结果
                print(f"DialogueExtractor提取失败: {extraction_result.get('message')}")
                return json.dumps({
                    "status": "error",
                    "message": f"AutoGen执行成功但提取失败: {extraction_result.get('message')}",
                    "student_description": f"学生{student_id}的教育信息分析（需手动解析）",
                    "problem_description": f"题目{problem_id}的教育信息分析（需手动解析）",
                    "skill_description": "相关技能的教育信息分析（需手动解析）",
                    "autogen_raw_result": str(result)[:500] + "..." if len(str(result)) > 500 else str(result)
                }, ensure_ascii=False, indent=2)
        else:
            # 无法提取messages
            return json.dumps({
                "status": "error",
                "message": "AutoGen执行成功但无法提取消息列表",
                "student_description": f"学生{student_id}的教育信息分析（需手动解析）",
                "problem_description": f"题目{problem_id}的教育信息分析（需手动解析）", 
                "skill_description": "相关技能的教育信息分析（需手动解析）",
                "autogen_raw_result": str(result)[:500] + "..." if len(str(result)) > 500 else str(result)
            }, ensure_ascii=False, indent=2)
        
    except Exception as e:
        # 改进异常处理，确保能获取到完整的错误信息
        import traceback
        error_detail = ""
        try:
            error_detail = str(e)
            if not error_detail:
                error_detail = f"{type(e).__name__}: {repr(e)}"
        except:
            error_detail = f"未知异常类型: {type(e).__name__}"
        
        # 获取完整的traceback信息
        full_traceback = traceback.format_exc()
        print(f"AutoGen调用异常详情: {error_detail}")
        print(f"完整traceback: {full_traceback}")
        
        error_result = {
            "status": "error",
            "message": f"AutoGen教育分析智能体组调用失败: {error_detail}",
            "student_description": f"学生{student_id}的基础信息分析（降级模式）",
            "problem_description": f"题目{problem_id}的基础内容分析（降级模式）",
            "skill_description": "相关技能的基础特征分析（降级模式）"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


# 测试函数
if __name__ == "__main__":
    # 测试调用
    result = call_autogen_education_analysis_team("73963", "75631")
    print("AutoGen教育分析智能体组测试结果:")
    print(result)
