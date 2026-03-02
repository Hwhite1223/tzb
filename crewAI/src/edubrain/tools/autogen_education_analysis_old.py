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

# 添加auto目录到路径
project_root = Path(__file__).parent.parent.parent.parent.parent
auto_path = project_root / "auto"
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
        print(f"[DEBUG] 开始AutoGen教育分析智能体组调用，学生ID: {student_id}, 题目ID: {problem_id}")
        
        if TeamManager is None:
            print("[DEBUG] TeamManager为None，返回错误")
            return json.dumps({
                "status": "error",
                "message": "AutoGen TeamManager未正确安装或导入失败",
                "student_description": f"学生{student_id}的基础信息分析",
                "problem_description": f"题目{problem_id}的基础内容分析", 
                "skill_description": "相关技能的基础特征分析"
            }, ensure_ascii=False, indent=2)
        
        # 初始化TeamManager
        print("开始初始化AutoGen TeamManager...")
        tm = TeamManager()
        print("TeamManager初始化成功")
        
        # 构建任务提示 - 要求明确的JSON输出格式
        task_prompt = f"""请各位智能体对学生ID "{student_id}" 在题目ID "{problem_id}" 上的学习交互进行一次完整的多维度分析。

请按照以下格式输出最终的JSON结果：
{{
  "student_description": "学生{student_id}的详细学习特征和认知能力分析",
  "problem_description": "题目{problem_id}的知识点、难度和教育价值分析", 
  "skill_description": "相关技能的掌握情况和学习路径建议"
}}

每位智能体请从自己的专业角度进行分析，最后汇总成统一的JSON格式。"""
        
        # 配置文件路径 - 直接使用GBK编码的team.json
        config_path = str(auto_path / "team.json")
        print(f"配置文件路径: {config_path}")
        
        # 检查配置文件是否存在
        if not os.path.exists(config_path):
            return json.dumps({
                "status": "error", 
                "message": f"AutoGen配置文件不存在: {config_path}",
                "student_description": f"学生{student_id}的基础信息分析",
                "problem_description": f"题目{problem_id}的基础内容分析",
                "skill_description": "相关技能的基础特征分析"
            }, ensure_ascii=False, indent=2)
        
        print("配置文件存在，开始执行任务...")
        
        # 运行异步任务
        async def run_analysis():
            try:
                print("开始调用tm.run方法...")
                result_stream = await tm.run(task=task_prompt, team_config=config_path)
                print(f"tm.run执行完成，结果类型: {type(result_stream)}")
                return result_stream
            except Exception as e:
                error_msg = f"AutoGen执行错误: {str(e)}"
                print(error_msg)
                return error_msg
        
        # 执行分析 - 检查是否已在事件循环中
        print("准备执行异步任务...")
        try:
            # 如果已经在事件循环中，使用当前循环
            loop = asyncio.get_running_loop()
            # 创建任务并在当前循环中执行
            task = loop.create_task(run_analysis())
            # 同步等待任务完成（这可能会阻塞，但在工具调用中是必要的）
            import concurrent.futures
            import threading
            
            # 在新线程中创建新的事件循环来运行任务
            def run_in_new_loop():
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                try:
                    return new_loop.run_until_complete(run_analysis())
                finally:
                    new_loop.close()
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                print("[DEBUG] 准备在新线程中执行AutoGen任务...")
                future = executor.submit(run_in_new_loop)
                print("[DEBUG] 等待AutoGen任务完成，最大等待300秒...")
                result = future.result(timeout=300)  # 300秒超时
                print(f"[DEBUG] AutoGen任务完成，结果类型: {type(result)}, 长度: {len(str(result)) if result else 0}")
                
        except RuntimeError as runtime_error:
            print(f"[DEBUG] RuntimeError: {runtime_error}，使用asyncio.run")
            # 如果没有运行的事件循环，直接使用asyncio.run
            result = asyncio.run(run_analysis())
            print(f"[DEBUG] asyncio.run完成，结果类型: {type(result)}, 长度: {len(str(result)) if result else 0}")
        
        except Exception as exec_error:
            print(f"[DEBUG] 执行异常: {exec_error}")
            raise exec_error
        
        # 处理结果
        if isinstance(result, str) and result.startswith("AutoGen执行错误:"):
            return json.dumps({
                "status": "error",
                "message": result,
                "student_description": f"学生{student_id}的基础信息分析",
                "problem_description": f"题目{problem_id}的基础内容分析",
                "skill_description": "相关技能的基础特征分析"
            }, ensure_ascii=False, indent=2)
        
        # 如果获得了结果，说明执行成功
        print(f"AutoGen执行成功，结果类型: {type(result)}")
        
        # 使用DialogueExtractor来提取智能体分析结果
        extractor = DialogueExtractor()
        
        # 处理TeamResult类型的返回值，提取messages
        messages = []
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
                    "autogen_raw_result": str(result)[:800] + "..." if len(str(result)) > 800 else str(result),
                    "student_description": extraction_result.get("student_description"),
                    "problem_description": extraction_result.get("problem_description"), 
                    "skill_description": extraction_result.get("skill_description")
                }, ensure_ascii=False, indent=2)
            else:
                # 提取失败，使用降级模式
                print(f"DialogueExtractor提取失败: {extraction_result.get('message')}")
        
        # 降级处理：如果无法正确提取，返回基础信息
        return json.dumps({
            "status": "partial_success",
            "message": "AutoGen执行成功，但无法完全提取智能体分析描述",
            "autogen_raw_result": str(result)[:800] + "..." if len(str(result)) > 800 else str(result),
            "student_description": f"学生{student_id}的教育信息分析（需手动解析）",
            "problem_description": f"题目{problem_id}的教育信息分析（需手动解析）",
            "skill_description": "相关技能的教育信息分析（需手动解析）",
            "extraction_error": extraction_result.get("message") if 'extraction_result' in locals() else "无法提取消息列表"
        }, ensure_ascii=False, indent=2)
        
        # 尝试从结果中提取更详细的描述信息
        try:
            print(f"开始解析AutoGen结果，使用文本: {raw_result_text[:200]}...")
            
            # 首先尝试解析JSON - 改进的正则表达式
            import re
            import json as json_module
            
            # 更宽松的JSON块查找，支持多行和嵌套
            json_patterns = [
                r'\{[^{}]*?"student_description"[^{}]*?"problem_description"[^{}]*?"skill_description"[^{}]*?\}',
                r'\{.*?"student_description".*?"problem_description".*?"skill_description".*?\}',
                r'\{[\s\S]*?"student_description"[\s\S]*?"problem_description"[\s\S]*?"skill_description"[\s\S]*?\}'
            ]
            
            json_parsed = False
            for pattern in json_patterns:
                json_match = re.search(pattern, raw_result_text, re.DOTALL)
                if json_match:
                    try:
                        parsed_json = json_module.loads(json_match.group())
                        if parsed_json.get("student_description"):
                            analysis_result["student_description"] = parsed_json["student_description"]
                        if parsed_json.get("problem_description"):
                            analysis_result["problem_description"] = parsed_json["problem_description"]
                        if parsed_json.get("skill_description"):
                            analysis_result["skill_description"] = parsed_json["skill_description"]
                        print("成功解析AutoGen返回的JSON格式")
                        json_parsed = True
                        break
                    except json_module.JSONDecodeError as json_error:
                        print(f"JSON解析失败 (模式 {pattern[:50]}...): {json_error}")
                        continue
            
            # 如果JSON解析失败，使用改进的关键词提取逻辑
            if not json_parsed:
                print("JSON解析失败，使用关键词提取逻辑")
                
                # 分割成行进行分析，寻找智能体的实际分析内容
                lines = [line.strip() for line in raw_result_text.split('\n') if line.strip()]
                
                # 优先查找智能体的具体分析内容，而不是模板化的描述
                for i, line in enumerate(lines):
                    # 查找包含具体分析的段落
                    if len(line) > 50:  # 过滤掉太短的行
                        
                        # 学生相关分析
                        if not analysis_result["student_description"] and any(keyword in line for keyword in ["学生", "Student", "学习者", "学习特征", "认知能力", "学习风格"]):
                            # 查找后续几行是否有更详细的描述
                            content_lines = [line]
                            for j in range(i+1, min(i+5, len(lines))):
                                if len(lines[j]) > 20 and not any(stop_word in lines[j] for stop_word in ["题目", "Problem", "技能", "Skill"]):
                                    content_lines.append(lines[j])
                                else:
                                    break
                            analysis_result["student_description"] = " ".join(content_lines)[:400]
                            print(f"提取学生描述: {analysis_result['student_description'][:100]}...")
                        
                        # 题目相关分析
                        if not analysis_result["problem_description"] and any(keyword in line for keyword in ["题目", "问题", "Problem", "知识点", "难度", "教育价值"]):
                            content_lines = [line]
                            for j in range(i+1, min(i+5, len(lines))):
                                if len(lines[j]) > 20 and not any(stop_word in lines[j] for stop_word in ["学生", "Student", "技能", "Skill"]):
                                    content_lines.append(lines[j])
                                else:
                                    break
                            analysis_result["problem_description"] = " ".join(content_lines)[:400]
                            print(f"提取题目描述: {analysis_result['problem_description'][:100]}...")
                        
                        # 技能相关分析
                        if not analysis_result["skill_description"] and any(keyword in line for keyword in ["技能", "知识", "Skill", "Knowledge", "掌握情况", "学习路径"]):
                            content_lines = [line]
                            for j in range(i+1, min(i+5, len(lines))):
                                if len(lines[j]) > 20 and not any(stop_word in lines[j] for stop_word in ["学生", "Student", "题目", "Problem"]):
                                    content_lines.append(lines[j])
                                else:
                                    break
                            analysis_result["skill_description"] = " ".join(content_lines)[:400]
                            print(f"提取技能描述: {analysis_result['skill_description'][:100]}...")
                
                # 如果关键词提取也失败，尝试从智能体对话中提取最有价值的内容
                if not any([analysis_result["student_description"], analysis_result["problem_description"], analysis_result["skill_description"]]):
                    print("关键词提取失败，尝试提取智能体对话中的有价值内容")
                    
                    # 查找最长的几行作为分析内容
                    meaningful_lines = [line for line in lines if len(line) > 30 and "INFO:" not in line and "DEBUG:" not in line]
                    meaningful_lines.sort(key=len, reverse=True)
                    
                    if len(meaningful_lines) >= 3:
                        analysis_result["student_description"] = meaningful_lines[0][:300]
                        analysis_result["problem_description"] = meaningful_lines[1][:300]
                        analysis_result["skill_description"] = meaningful_lines[2][:300]
                        print("使用最长行作为分析内容")
        
            # 最后检查，如果仍然没有提取到有效内容，提供明确的错误信息
            if not any([analysis_result["student_description"], analysis_result["problem_description"], analysis_result["skill_description"]]):
                analysis_result["status"] = "warning"
                analysis_result["message"] = "AutoGen智能体组执行成功，但无法解析出结构化的分析结果"
                analysis_result["student_description"] = f"无法从智能体组结果中提取学生{student_id}的具体分析"
                analysis_result["problem_description"] = f"无法从智能体组结果中提取题目{problem_id}的具体分析"
                analysis_result["skill_description"] = "无法从智能体组结果中提取技能的具体分析"
                
        except Exception as parse_error:
            print(f"结果解析警告: {parse_error}")
            # 如果解析出错，使用原始结果的前几行作为内容
            lines = raw_result_text.split('\n')[:10]
            content_lines = [line for line in lines if len(line.strip()) > 20]
            if len(content_lines) >= 3:
                analysis_result["student_description"] = content_lines[0][:200]
                analysis_result["problem_description"] = content_lines[1][:200] 
                analysis_result["skill_description"] = content_lines[2][:200]
        
        return json.dumps(analysis_result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        # 改进异常处理，确保能获取到完整的错误信息
        import traceback
        error_detail = ""
        try:
            error_detail = str(e)
            if not error_detail:  # 如果str(e)为空，尝试获取异常类型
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
            "traceback": full_traceback[:1000],  # 限制traceback长度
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
