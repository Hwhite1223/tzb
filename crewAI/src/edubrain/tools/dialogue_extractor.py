#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话历史侦察与提取器
用于从AutoGen的复杂对话历史中，精确地提取出智能体分析报告
"""

import json
import re
from typing import Dict, Any, List


class DialogueExtractor:
    """
    一个强大的对话历史侦察与提取器。
    用于从AutoGen的复杂对话历史中，精确地提取出由特定智能体生成的最终报告。
    """
    def __init__(self, target_agent_names: List[str] = None):
        """
        初始化提取器。
        
        Args:
            target_agent_names: 要寻找的智能体名称列表，如果为None则查找所有智能体的最终报告
        """
        self.target_agent_names = target_agent_names or []

    def extract_final_report(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        从完整的消息列表中，侦察并提取最终报告。
        
        Args:
            messages: AutoGen返回的完整messages列表。
            
        Returns:
            一个字典，包含提取状态和结果。
        """
        # 1. 从后往前，寻找包含描述信息的最后一次有效发言
        raw_content_string = None
        found_agent = None
        
        for msg in reversed(messages):
            # 检查消息内容是否包含我们需要的描述字段
            content = self._extract_content(msg)
            if content and self._contains_descriptions(content):
                raw_content_string = content
                found_agent = msg.get("source", msg.get("name", "Unknown"))
                break

        if raw_content_string is None:
            # 如果没找到包含描述的消息，尝试找最后一条有效消息
            for msg in reversed(messages):
                content = self._extract_content(msg)
                if content and len(content.strip()) > 50:  # 至少50个字符
                    raw_content_string = content
                    found_agent = msg.get("source", msg.get("name", "Unknown"))
                    break

        if raw_content_string is None:
            return {
                "status": "error",
                "message": "在对话历史中未能找到任何有效的分析内容。"
            }

        print(f"找到来自 '{found_agent}' 的分析内容，长度: {len(raw_content_string)}")
        
        # 2. 调用健壮的解析函数
        return self._parse_and_extract_descriptions(raw_content_string)
    
    def _extract_content(self, msg: Dict[str, Any]) -> str:
        """从消息中提取文本内容"""
        content = msg.get("content", "")
        
        if isinstance(content, list):
            # 处理复杂列表格式（如星火的图文混合）
            text_parts = []
            for part in content:
                if isinstance(part, dict) and part.get('type') == 'text':
                    text_parts.append(part.get('text', ''))
                elif isinstance(part, str):
                    text_parts.append(part)
            return "\n".join(text_parts)
        else:
            return str(content)
    
    def _contains_descriptions(self, content: str) -> bool:
        """检查内容是否包含我们需要的描述字段"""
        keywords = ['student_description', 'problem_description', 'skill_description',
                   '学生', '题目', '问题', '技能', '知识']
        return any(keyword in content for keyword in keywords)

    def _parse_and_extract_descriptions(self, content_string: str) -> Dict[str, Any]:
        """
        清理和解析字符串，提取描述信息。
        """
        # 1. 清理输入字符串
        cleaned_string = content_string.strip()
        if cleaned_string.endswith("TERMINATE"):
            cleaned_string = cleaned_string[:-len("TERMINATE")].strip()
        
        # 移除代码块标记
        if cleaned_string.startswith("```json"):
            cleaned_string = cleaned_string.replace("```json", "").strip()
        if cleaned_string.endswith("```"):
            cleaned_string = cleaned_string.replace("```", "").strip()

        # 2. 尝试JSON解析
        try:
            structured_data = json.loads(cleaned_string)
            
            student_desc = structured_data.get("student_description", "")
            problem_desc = structured_data.get("problem_description", "")
            skill_desc = structured_data.get("skill_description", "")
            
            if student_desc or problem_desc or skill_desc:
                print("成功解析JSON格式的智能体报告")
                return {
                    "status": "success",
                    "message": "成功从AutoGen智能体组提取描述信息",
                    "student_description": student_desc or "未提供学生描述",
                    "problem_description": problem_desc or "未提供题目描述",
                    "skill_description": skill_desc or "未提供技能描述"
                }
        except (json.JSONDecodeError, TypeError) as e:
            print(f"JSON解析失败: {e}")
        
        # 3. 如果JSON解析失败，使用关键词提取
        return self._fallback_text_extraction(content_string)

    def _fallback_text_extraction(self, content_string: str) -> Dict[str, Any]:
        """
        如果JSON解析失败，尝试用关键词匹配作为最后的补救措施。
        """
        print("使用关键词提取模式")
        
        # 改进的正则表达式模式 - 增强JSON键匹配
        patterns = {
            'student': [
                # 标准JSON格式匹配
                r'"student_description"\s*:\s*"([^"]+)"',
                # 支持跨行的JSON格式
                r'"student_description"\s*:\s*"([^"]{1,1000})"',
                # 支持单引号格式
                r"'student_description'\s*:\s*'([^']+)'",
                # 更灵活的键格式
                r'student_description["\']?\s*:\s*["\']([^"\']+)["\']',
                # 中文描述匹配
                r'学生.*?描述[：:]\s*([^\n]{20,200})',
                r'学生.*?特征[：:]\s*([^\n]{20,200})',
                r'该生.*?([^\n]{30,200})'
            ],
            'problem': [
                # 标准JSON格式匹配
                r'"problem_description"\s*:\s*"([^"]+)"',
                # 支持跨行的JSON格式
                r'"problem_description"\s*:\s*"([^"]{1,1000})"',
                # 支持单引号格式
                r"'problem_description'\s*:\s*'([^']+)'",
                # 更灵活的键格式
                r'problem_description["\']?\s*:\s*["\']([^"\']+)["\']',
                # 中文描述匹配
                r'题目.*?描述[：:]\s*([^\n]{20,200})',
                r'问题.*?分析[：:]\s*([^\n]{20,200})',
                r'本题.*?([^\n]{30,200})'
            ],
            'skill': [
                # 标准JSON格式匹配
                r'"skill_description"\s*:\s*"([^"]+)"',
                # 支持跨行的JSON格式
                r'"skill_description"\s*:\s*"([^"]{1,1000})"',
                # 支持单引号格式
                r"'skill_description'\s*:\s*'([^']+)'",
                # 更灵活的键格式
                r'skill_description["\']?\s*:\s*["\']([^"\']+)["\']',
                # 中文描述匹配
                r'技能.*?描述[：:]\s*([^\n]{20,200})',
                r'知识.*?分析[：:]\s*([^\n]{20,200})',
                r'技能.*?([^\n]{30,200})'
            ]
        }
        
        results = {}
        for desc_type, pattern_list in patterns.items():
            for i, pattern in enumerate(pattern_list):
                match = re.search(pattern, content_string, re.DOTALL | re.IGNORECASE)
                if match:
                    extracted_text = match.group(1).strip()
                    # 清理提取的文本
                    if extracted_text and len(extracted_text) > 5:
                        results[desc_type] = extracted_text
                        print(f"✅ 通过模式{i+1}提取到{desc_type}描述: {extracted_text[:50]}...")
                        break
                    else:
                        abc=1 # print(f"⚠️ 模式{i+1}匹配但内容过短: {extracted_text}")
                else:
                    abc=2 # print(f"❌ 模式{i+1}未匹配到{desc_type}: {pattern[:50]}...")
        
        print(f"🔍 关键词匹配结果: {list(results.keys())}")
        
        if not results:
            # 最后的尝试：分析文本段落
            paragraphs = [p.strip() for p in content_string.split('\n') if len(p.strip()) > 30]
            for paragraph in paragraphs[:5]:  # 只检查前5个段落
                if '学生' in paragraph and 'student' not in results:
                    results['student'] = paragraph[:200]
                elif ('题目' in paragraph or '问题' in paragraph) and 'problem' not in results:
                    results['problem'] = paragraph[:200]
                elif ('技能' in paragraph or '知识' in paragraph) and 'skill' not in results:
                    results['skill'] = paragraph[:200]
        
        if results:
            return {
                "status": "fallback_success",
                "message": "通过关键词匹配提取到部分描述信息",
                "student_description": results.get('student', '未能提取到学生描述'),
                "problem_description": results.get('problem', '未能提取到题目描述'),
                "skill_description": results.get('skill', '未能提取到技能描述')
            }
        else:
            return {
                "status": "error",
                "message": "无法从智能体分析中提取描述信息",
                "raw_content": content_string[:500] + "..." if len(content_string) > 500 else content_string
            }
