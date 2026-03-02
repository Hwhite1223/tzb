#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
描述生成工具：按 prompts_descriptions 的规范先生成 prompts，再用 SiliconFlow 生成 descriptions。
严格禁止自创提示词，系统提示词内容照抄 prompts_descriptions 下的实现。
"""

import os
import json
import logging
import requests
from typing import Dict
from crewai.tools import tool

logger = logging.getLogger(__name__)

# 系统提示词（照抄 prompts_descriptions 中的内容片段）
STUDENT_SYSTEM_PROMPT = (
    "You are a professional AI learning advisor. Based on student data, complete diagnostic analysis and respond in JSON format with these 4 sections: {\"comprehensive_diagnosis\": \"content\", \"core_issues\": \"content\", \"learning_plan\": \"content\", \"motivation\": \"content\"}. Keep each section concise and practical."
)

PROBLEM_SYSTEM_PROMPT = (
    "You are a professional educational assessment specialist. Based on problem data, generate educational problem descriptions in a concise, analytical format suitable for educators. Focus on objective analysis and practical insights."
)

SKILL_SYSTEM_PROMPT = (
    "You are a professional AI educational analyst specializing in mathematics knowledge systems. Based on DKG knowledge graph data, generate comprehensive skill descriptions that highlight data-driven educational insights. Respond in JSON format with one section: {\"skill_description\": \"content\"}. Keep the description professional, accurate, and 200-250 words."
)


def _siliconflow_chat(prompt: str, system_prompt: str, model: str = None, temperature: float = 0.2, timeout: int = 60) -> str:
    """调用 SiliconFlow Chat Completions 生成文本，返回字符串。"""
    api_key = os.getenv("SILICONFLOW_API_KEY", "")
    base_url = os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1")
    model = model or os.getenv("SF_CHAT_MODEL", "deepseek-ai/DeepSeek-V3")
    url = f"{base_url.rstrip('/')}/chat/completions"

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return content.strip() if content else ""
    except Exception as e:
        logger.error(f"SiliconFlow 调用失败: {e}")
        return ""


@tool
def build_student_prompt(student_json: str) -> str:
    """基于学生JSON数据构造标准prompt（返回纯文本）。"""
    try:
        return f"STUDENT DATA (JSON):\n{student_json}"
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def build_problem_prompt(problem_json: str) -> str:
    """基于题目JSON数据构造标准prompt（返回纯文本）。"""
    try:
        return f"PROBLEM DATA (JSON):\n{problem_json}"
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def build_skill_prompt(skill_json: str) -> str:
    """基于技能JSON数据构造标准prompt（返回纯文本）。"""
    try:
        return f"SKILL DATA (JSON):\n{skill_json}"
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def generate_student_description(student_prompt: str) -> str:
    """使用 SiliconFlow 按学生系统提示词生成描述。"""
    content = _siliconflow_chat(student_prompt, STUDENT_SYSTEM_PROMPT)
    return content if content else json.dumps({"error": "empty_response"}, ensure_ascii=False)


@tool
def generate_problem_description(problem_prompt: str) -> str:
    """使用 SiliconFlow 按题目系统提示词生成描述。"""
    content = _siliconflow_chat(problem_prompt, PROBLEM_SYSTEM_PROMPT)
    return content if content else json.dumps({"error": "empty_response"}, ensure_ascii=False)


@tool
def generate_skill_description(skill_prompt: str) -> str:
    """使用 SiliconFlow 按技能系统提示词生成描述。"""
    content = _siliconflow_chat(skill_prompt, SKILL_SYSTEM_PROMPT)
    return content if content else json.dumps({"error": "empty_response"}, ensure_ascii=False)
