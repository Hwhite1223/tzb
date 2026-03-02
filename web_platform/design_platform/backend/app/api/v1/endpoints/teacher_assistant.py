"""
教师助手API端点
提供AI驱动的教学支持功能
"""
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
import json
import asyncio
from datetime import datetime

from app.core.database import get_db
from app.services.llm_service import LLMService
from app.services.cognitive_diagnosis_service import CognitiveDiagnosisService
from app.services.learning_planning_service import LearningPlanningService

router = APIRouter()

# 请求模型
class ChatRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None

class DiagnosisReportRequest(BaseModel):
    student_id: str
    experiment_id: Optional[int] = None
    additional_context: Optional[Dict[str, Any]] = None

class LearningPathRequest(BaseModel):
    student_id: str
    subject: str
    current_level: Optional[str] = None
    learning_goals: Optional[list] = None

# 服务实例将在每个端点中通过依赖注入创建

@router.post("/chat")
async def chat_with_assistant(request: ChatRequest, db: Session = Depends(get_db)):
    """
    与教师助手进行对话
    """
    try:
        # 创建服务实例
        llm_service = LLMService()

        # 构建系统提示词
        system_prompt = """你是一个专业的教师助手AI，专门帮助教师处理各种教学相关的任务。

你具备以下核心能力：
1. 认知诊断分析：分析学生的学习状态和知识掌握情况
2. 学习路径推荐：基于学生情况提供个性化的学习建议
3. 教学内容生成：协助教师创建教学材料和评估内容
4. 数据分析解读：帮助教师理解学生的学习数据和表现
5. 教学策略建议：提供有效的教学方法和策略

请用专业、友好的语气回答问题，提供实用的建议和解决方案。
如果用户询问具体学生的诊断报告或学习路径，请引导他们使用相应的专门功能。"""

        # 调用LLM服务
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": request.message}
        ]

        response = await llm_service._call_llm_api(json.dumps(messages))
        
        return {
            "success": True,
            "response": response.get("choices", [{}])[0].get("message", {}).get("content", ""),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对话失败: {str(e)}")

@router.post("/chat/stream")
async def chat_stream(request: ChatRequest, db: Session = Depends(get_db)):
    """
    流式对话接口
    """
    async def generate_response():
        try:
            # 创建服务实例
            llm_service = LLMService()

            system_prompt = """你是一个专业的教师助手AI，专门帮助教师处理各种教学相关的任务。

你具备以下核心能力：
1. 认知诊断分析：分析学生的学习状态和知识掌握情况
2. 学习路径推荐：基于学生情况提供个性化的学习建议
3. 教学内容生成：协助教师创建教学材料和评估内容
4. 数据分析解读：帮助教师理解学生的学习数据和表现
5. 教学策略建议：提供有效的教学方法和策略

请用专业、友好的语气回答问题，提供实用的建议和解决方案。
如果用户询问具体学生的诊断报告或学习路径，请引导他们使用相应的专门功能。"""

            # 构建消息
            prompt = f"系统提示: {system_prompt}\n\n用户问题: {request.message}"

            # 流式生成响应
            async for chunk in llm_service._call_llm_api_stream(prompt):
                yield f"data: {json.dumps({'content': chunk})}\n\n"

            yield f"data: {json.dumps({'done': True})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate_response(),
        media_type="text/plain",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )

@router.post("/diagnosis-report")
async def generate_diagnosis_report(request: DiagnosisReportRequest, db: Session = Depends(get_db)):
    """
    生成学生认知诊断报告
    """
    try:
        # 创建服务实例
        llm_service = LLMService()
        diagnosis_service = CognitiveDiagnosisService(db)

        # 获取学生诊断数据
        if request.experiment_id:
            diagnosis_data = await diagnosis_service.diagnose_student(
                request.student_id,
                request.experiment_id
            )
        else:
            # 使用模拟数据或默认实验
            diagnosis_data = {
                "student_id": request.student_id,
                "knowledge_states": {"数学基础": 0.7, "代数": 0.5, "几何": 0.8},
                "overall_ability": 0.67,
                "weak_areas": ["代数运算", "方程求解"],
                "strong_areas": ["几何图形", "基础计算"]
            }

        # 生成LLM报告
        report = await llm_service.generate_diagnosis_report(diagnosis_data)
        
        return {
            "success": True,
            "student_id": request.student_id,
            "report": report,
            "diagnosis_data": diagnosis_data,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成诊断报告失败: {str(e)}")

@router.post("/learning-path")
async def recommend_learning_path(request: LearningPathRequest, db: Session = Depends(get_db)):
    """
    推荐学习路径
    """
    try:
        # 创建服务实例
        llm_service = LLMService()

        # 获取学生当前状态（这里使用模拟数据）
        student_profile = {
            "student_id": request.student_id,
            "subject": request.subject,
            "current_level": request.current_level or "中等",
            "learning_goals": request.learning_goals or ["提高基础能力", "加强薄弱环节"]
        }

        # 生成学习路径推荐
        path_recommendation = await llm_service.recommend_learning_path(
            request.student_id,
            request.subject,
            request.current_level
        )
        
        return {
            "success": True,
            "student_id": request.student_id,
            "subject": request.subject,
            "learning_path": path_recommendation,
            "student_profile": student_profile,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成学习路径失败: {str(e)}")

@router.get("/capabilities")
async def get_assistant_capabilities():
    """
    获取教师助手的能力列表
    """
    return {
        "capabilities": [
            {
                "name": "认知诊断分析",
                "description": "分析学生的学习状态和知识掌握情况",
                "endpoint": "/diagnosis-report",
                "example": "我希望得到学生123的认知诊断报告"
            },
            {
                "name": "学习路径推荐", 
                "description": "基于学生情况提供个性化的学习建议",
                "endpoint": "/learning-path",
                "example": "请为张三学生提供数学学科的学习路径推荐"
            },
            {
                "name": "教学内容生成",
                "description": "协助教师创建教学材料和评估内容",
                "endpoint": "/chat",
                "example": "帮我设计一个关于二次函数的教学方案"
            },
            {
                "name": "数据分析解读",
                "description": "帮助教师理解学生的学习数据和表现", 
                "endpoint": "/chat",
                "example": "帮我分析班级整体的学习情况"
            },
            {
                "name": "教学策略建议",
                "description": "提供有效的教学方法和策略",
                "endpoint": "/chat", 
                "example": "学生学习动机不足，有什么建议？"
            }
        ],
        "features": [
            "智能对话交互",
            "流式响应输出", 
            "多模态输入支持（概念展示）",
            "个性化推荐",
            "实时数据分析"
        ]
    }

@router.get("/health")
async def health_check():
    """
    健康检查
    """
    return {
        "status": "healthy",
        "service": "teacher-assistant",
        "timestamp": datetime.now().isoformat(),
        "llm_service": "available" if llm_service else "unavailable"
    }
