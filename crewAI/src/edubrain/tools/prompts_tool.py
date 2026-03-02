#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prompts 工具 - 构建并产出描述，严格复用 prompts_descriptions 中的提示词结构
注意：这里只做薄封装，将DKG获取的数据拼接进prompt，再调用硅基Flow的对话接口生成描述
"""

import os
import json
import logging
import requests
from crewai.tools import tool

logger = logging.getLogger(__name__)


def _chat(system_prompt: str, user_prompt: str, max_tokens: int = 800) -> str:
    api_key = os.getenv("SILICONFLOW_API_KEY")
    base_url = os.getenv("SILICON_API_BASE_URL", "https://api.siliconflow.cn/v1")
    if not api_key:
        raise RuntimeError("SILICONFLOW_API_KEY 未设置")

    url = f"{base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.5,
        "top_p": 0.8,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=90)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"].strip()


# 学生描述：复用 generate_student_descriptions.py 的提示结构（英文、JSON结构）
STUDENT_SYSTEM = (
    "You are a professional AI learning advisor. Based on student data, "
    "complete diagnostic analysis and respond in JSON format with these 4 sections: "
    '{"comprehensive_diagnosis": "content", "core_issues": "content", "learning_plan": "content", "motivation": "content"}. '
    "Keep each section concise and practical."
)

STUDENT_USER_TEMPLATE = (
    "Professional Diagnostic Task\nAs a professional AI learning advisor, please complete the following diagnostic analysis based on the detailed learning data:\n\n"
    "[Student Data JSON]\n{student_json}\n\n"
    "Please complete the above diagnostic analysis with a professional, warm, and constructive tone, ensuring recommendations are specific, actionable, and inspiring."
)


# 问题描述：复用 generate_problem_descriptions.py 的提示结构（英文，单段）
PROBLEM_SYSTEM = (
    "You are a professional educational assessment specialist. Based on problem data, generate educational problem descriptions in a concise, analytical format suitable for educators. "
    "Focus on objective analysis and practical insights."
)

PROBLEM_USER_TEMPLATE = (
    "Educational Problem Analysis Task\n\nAs a professional educational assessment specialist, please analyze the following problem data and generate a comprehensive problem description for educators.\n\n"
    "[Problem Data JSON]\n{problem_json}\n\n"
    "Requirements:\n- Write in professional, clear English suitable for educators\n- Structure as a single continuous paragraph without line breaks\n- Keep within 100-200 words"
)


# 技能描述：复用 generate_skill_descriptions.py 的提示结构（英文、JSON输出）
SKILL_SYSTEM = (
    "You are a professional AI educational analyst specializing in mathematics knowledge systems. Based on DKG knowledge graph data, generate comprehensive skill descriptions that highlight data-driven educational insights. "
    "Respond in JSON format with one section: {\"skill_description\": \"content\"}. Keep the description professional, accurate, and 200-250 words."
)

SKILL_USER_TEMPLATE = (
    "Professional Educational Analysis Task\n\nAs a professional AI educational analyst, please generate a comprehensive skill description based on the detailed DKG knowledge graph analysis data provided:\n\n"
    "[Skill Data JSON]\n{skill_json}\n\n"
    "Please complete the skill description analysis with a professional, authoritative, and data-driven tone, ensuring the description is comprehensive and insightful."
)


@tool
def build_student_prompt(student_json: str) -> str:
    """根据学生画像JSON构建学生描述prompt（字符串）。"""
    try:
        _ = json.loads(student_json)  # 验证JSON
        prompt = STUDENT_USER_TEMPLATE.format(student_json=student_json)
        return json.dumps({"system": STUDENT_SYSTEM, "user": prompt}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def build_problem_prompt(problem_json: str) -> str:
    """根据题目详情JSON构建问题描述prompt（字符串）。"""
    try:
        _ = json.loads(problem_json)
        prompt = PROBLEM_USER_TEMPLATE.format(problem_json=problem_json)
        return json.dumps({"system": PROBLEM_SYSTEM, "user": prompt}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def build_skill_prompt(skill_json: str) -> str:
    """根据技能详情JSON构建技能描述prompt（字符串）。"""
    try:
        _ = json.loads(skill_json)
        prompt = SKILL_USER_TEMPLATE.format(skill_json=skill_json)
        return json.dumps({"system": SKILL_SYSTEM, "user": prompt}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


@tool
def generate_description(prompt_bundle_json: str) -> str:
    """
    调用大模型生成描述。入参为JSON：{"system": "...", "user": "..."}
    返回纯文本描述。
    """
    try:
        bundle = json.loads(prompt_bundle_json)
        system_prompt = bundle.get("system", "")
        user_prompt = bundle.get("user", "")
        content = _chat(system_prompt, user_prompt, max_tokens=800)
        return json.dumps({"description": content}, ensure_ascii=False)
    except Exception as e:
        logger.error(f"生成描述失败: {e}")
        return json.dumps({"error": str(e), "description": ""}, ensure_ascii=False)





