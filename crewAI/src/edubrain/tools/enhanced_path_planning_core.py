#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强路径规划工具的核心功能实现（第二部分）
包含学习路径生成、数据整合和工具接口
"""

import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from crewai.tools import tool

logger = logging.getLogger(__name__)

class IntegratedLearningPathPlanner:
    """集成学习路径规划器的继续实现"""
    
    def extract_multimodal_insights(self, multimodal_data):
        """从多模态数据中提取学习洞察"""
        insights = {
            'visual_elements_detected': False,
            'learning_modality_preference': 'mixed',
            'visual_complexity': 'medium',
            'recommended_visual_aids': []
        }
        
        try:
            if isinstance(multimodal_data, str):
                multimodal_data = json.loads(multimodal_data)
            
            # 检查图像分析数据
            if 'image_analysis' in multimodal_data:
                image_data = multimodal_data['image_analysis']
                if image_data.get('has_image', False):
                    insights['visual_elements_detected'] = True
                    insights['learning_modality_preference'] = 'visual'
                    
                    # 分析图像描述以确定复杂度
                    description = image_data.get('description', '')
                    if any(keyword in description for keyword in ['复杂', '多个', '详细']):
                        insights['visual_complexity'] = 'high'
                    elif any(keyword in description for keyword in ['简单', '基础', '清晰']):
                        insights['visual_complexity'] = 'low'
                    
                    # 推荐视觉辅助工具
                    if '图形' in description or '几何' in description:
                        insights['recommended_visual_aids'].append('几何画板')
                        insights['recommended_visual_aids'].append('图形可视化工具')
                    if '图表' in description or '数据' in description:
                        insights['recommended_visual_aids'].append('数据可视化工具')
                        insights['recommended_visual_aids'].append('图表制作软件')
                        
        except Exception as e:
            logger.warning(f"多模态数据解析失败: {e}")
        
        return insights
    
    def extract_diagnosis_insights(self, diagnosis_data):
        """从认知诊断数据中提取学习洞察"""
        insights = {
            'overall_mastery_level': 'medium',
            'learning_pattern': 'balanced',
            'attention_areas': [],
            'strength_areas': [],
            'diagnostic_reliability': 'medium'
        }
        
        try:
            if isinstance(diagnosis_data, str):
                diagnosis_data = json.loads(diagnosis_data)
            
            # 分析ORCDF诊断结果
            if 'orcdf_diagnosis' in diagnosis_data:
                orcdf = diagnosis_data['orcdf_diagnosis']
                overall_mastery = orcdf.get('overall_mastery', 0.5)
                
                if overall_mastery >= 0.7:
                    insights['overall_mastery_level'] = 'high'
                elif overall_mastery >= 0.5:
                    insights['overall_mastery_level'] = 'medium'
                else:
                    insights['overall_mastery_level'] = 'low'
                
                # 分析薄弱和强势技能
                weak_skills = orcdf.get('weak_skills', {})
                strong_skills = orcdf.get('strong_skills', {})
                
                if weak_skills.get('indices'):
                    insights['attention_areas'] = weak_skills['indices'][:5]  # 前5个最薄弱的
                
                if strong_skills.get('indices'):
                    insights['strength_areas'] = strong_skills['indices'][:3]  # 前3个最强的
            
            # 分析嵌入增强结果
            if 'embedding_analysis' in diagnosis_data:
                embedding = diagnosis_data['embedding_analysis']
                if embedding.get('embedding_quality') == 'good':
                    insights['diagnostic_reliability'] = 'high'
                
                # 分析相似度模式
                similarities = embedding.get('similarities', {})
                student_problem_sim = similarities.get('student_problem', 0)
                if student_problem_sim > 0.5:
                    insights['learning_pattern'] = 'topic_focused'
                elif student_problem_sim < -0.2:
                    insights['learning_pattern'] = 'exploratory'
                    
        except Exception as e:
            logger.warning(f"认知诊断数据解析失败: {e}")
        
        return insights
    
    def synthesize_learning_path(self, afm_analysis=None, multimodal_insights=None, 
                               diagnosis_insights=None, target_improvement=0.2, time_weeks=4):
        """综合各种数据生成学习路径"""
        
        # 确定学习重点
        focus_areas = self.determine_focus_areas(afm_analysis, multimodal_insights, diagnosis_insights)
        
        # 生成学习阶段
        learning_phases = self.generate_learning_phases(focus_areas, time_weeks, target_improvement)
        
        # 生成个性化建议
        personalized_recommendations = self.generate_personalized_recommendations(
            afm_analysis, multimodal_insights, diagnosis_insights
        )
        
        # 生成评估策略
        assessment_strategy = self.generate_assessment_strategy(time_weeks, focus_areas)
        
        return {
            'focus_areas': focus_areas,
            'learning_phases': learning_phases,
            'personalized_recommendations': personalized_recommendations,
            'assessment_strategy': assessment_strategy,
            'adaptation_triggers': [
                '连续两周进步停滞',
                '目标知识点掌握度低于预期10%',
                '学习兴趣或动机显著下降',
                '出现新的薄弱知识点'
            ]
        }
    
    def determine_focus_areas(self, afm_analysis, multimodal_insights, diagnosis_insights):
        """确定学习重点领域"""
        focus_areas = []
        
        # 从AFM分析获取薄弱点
        if afm_analysis and afm_analysis.get('weak_points'):
            weak_points = afm_analysis['weak_points'][:10]  # 前10个最薄弱的
            
            for point in weak_points:
                focus_areas.append({
                    'knowledge_id': point['knowledge_id'],
                    'knowledge_name': point['knowledge_name'],
                    'current_mastery': point['mastery_score'],
                    'priority': point['improvement_priority'],
                    'source': 'AFM_prediction',
                    'target_mastery': min(0.85, point['mastery_score'] + 0.2)
                })
        
        # 从认知诊断获取注意领域
        if diagnosis_insights and diagnosis_insights.get('attention_areas'):
            for idx in diagnosis_insights['attention_areas'][:5]:
                # 检查是否已经在AFM结果中
                if not any(area['knowledge_id'] == idx for area in focus_areas):
                    focus_areas.append({
                        'knowledge_id': idx,
                        'knowledge_name': f'Knowledge_Point_{idx}',
                        'current_mastery': 0.4,  # 估计值
                        'priority': '高',
                        'source': 'ORCDF_diagnosis',
                        'target_mastery': 0.7
                    })
        
        # 根据多模态洞察调整优先级
        if multimodal_insights and multimodal_insights.get('visual_elements_detected'):
            for area in focus_areas:
                if any(keyword in area['knowledge_name'].lower() 
                      for keyword in ['geometry', 'graph', 'visual', '几何', '图形']):
                    area['visual_enhanced'] = True
                    area['recommended_approach'] = 'visual_learning'
        
        return focus_areas[:12]  # 最多关注12个知识点
    
    def generate_learning_phases(self, focus_areas, time_weeks, target_improvement):
        """生成分阶段学习计划"""
        phases = []
        
        # 按优先级分组
        urgent_areas = [area for area in focus_areas if area['priority'] == '紧急']
        high_areas = [area for area in focus_areas if area['priority'] == '高']
        medium_areas = [area for area in focus_areas if area['priority'] == '中']
        
        # 阶段1：紧急补强（如果有紧急领域）
        if urgent_areas:
            phase1_duration = max(1, time_weeks // 4)
            phases.append({
                'phase_number': 1,
                'phase_name': '紧急补强阶段',
                'duration_weeks': phase1_duration,
                'target_areas': urgent_areas[:4],
                'learning_objectives': [
                    '快速提升最薄弱知识点',
                    '建立基础概念框架',
                    '消除学习障碍'
                ],
                'learning_methods': [
                    '一对一辅导',
                    '基础概念强化',
                    '即时反馈练习',
                    '错误诊断与纠正'
                ],
                'success_criteria': f'目标领域掌握度平均提升{target_improvement*0.8:.1f}以上'
            })
        
        # 阶段2：重点提升
        if high_areas:
            remaining_weeks = time_weeks - sum(p['duration_weeks'] for p in phases)
            phase2_duration = max(1, remaining_weeks // 2)
            phases.append({
                'phase_number': 2,
                'phase_name': '重点提升阶段',
                'duration_weeks': phase2_duration,
                'target_areas': high_areas[:5],
                'learning_objectives': [
                    '强化重点知识掌握',
                    '提升问题解决能力',
                    '发展学习策略'
                ],
                'learning_methods': [
                    '专题深度学习',
                    '案例分析练习',
                    '同伴协作学习',
                    '项目式学习'
                ],
                'success_criteria': f'目标领域掌握度平均提升{target_improvement:.1f}以上'
            })
        
        # 阶段3：综合巩固
        if medium_areas:
            remaining_weeks = time_weeks - sum(p['duration_weeks'] for p in phases)
            if remaining_weeks > 0:
                phases.append({
                    'phase_number': 3,
                    'phase_name': '综合巩固阶段',
                    'duration_weeks': remaining_weeks,
                    'target_areas': medium_areas[:5],
                    'learning_objectives': [
                        '巩固已学知识',
                        '提升综合应用能力',
                        '培养自主学习能力'
                    ],
                    'learning_methods': [
                        '综合应用练习',
                        '创新项目实践',
                        '知识迁移训练',
                        '自主探索学习'
                    ],
                    'success_criteria': f'整体掌握度达到良好水平（0.7以上）'
                })
        
        return phases
    
    def generate_personalized_recommendations(self, afm_analysis, multimodal_insights, diagnosis_insights):
        """生成个性化学习建议"""
        recommendations = {
            'learning_style_adaptations': [],
            'resource_preferences': [],
            'interaction_methods': [],
            'motivation_strategies': []
        }
        
        # 基于多模态洞察的建议
        if multimodal_insights:
            if multimodal_insights.get('visual_elements_detected'):
                recommendations['learning_style_adaptations'].append(
                    '优先使用视觉化学习材料，包括图表、动画和互动演示'
                )
                recommendations['resource_preferences'].extend([
                    '图形化教学软件',
                    '可视化学习平台',
                    '交互式几何工具'
                ])
            
            if multimodal_insights.get('visual_complexity') == 'high':
                recommendations['interaction_methods'].append(
                    '采用分步骤可视化方法，将复杂概念分解为简单步骤'
                )
        
        # 基于认知诊断的建议
        if diagnosis_insights:
            mastery_level = diagnosis_insights.get('overall_mastery_level', 'medium')
            
            if mastery_level == 'low':
                recommendations['motivation_strategies'].extend([
                    '设置小步骤可达成目标，增强学习信心',
                    '采用游戏化学习方式提升参与度',
                    '提供及时正面反馈和鼓励'
                ])
            elif mastery_level == 'high':
                recommendations['interaction_methods'].extend([
                    '提供挑战性学习任务',
                    '鼓励深度思考和创新应用',
                    '安排同伴教学或导师角色'
                ])
        
        # 基于AFM分析的建议
        if afm_analysis and afm_analysis.get('reliability') == 'high':
            recommendations['resource_preferences'].append(
                '基于AI预测的个性化练习题推荐系统'
            )
            recommendations['interaction_methods'].append(
                '动态调整学习难度和内容顺序'
            )
        
        return recommendations
    
    def generate_assessment_strategy(self, time_weeks, focus_areas):
        """生成评估策略"""
        return {
            'assessment_frequency': '每周一次' if time_weeks <= 4 else '每两周一次',
            'assessment_methods': [
                '知识点掌握度测评',
                '综合应用能力评估', 
                '学习进度自评',
                '同伴互评（如适用）'
            ],
            'key_indicators': [
                '目标知识点掌握度变化',
                '学习时间效率',
                '错误类型和频率',
                '学习主动性和参与度'
            ],
            'adjustment_schedule': [
                {'week': i+1, 'focus': '进度检查和路径微调'} 
                for i in range(0, time_weeks, 2)
            ]
        }
    
    def generate_integration_summary(self, result):
        """生成数据整合总结"""
        data_sources = result.get('data_sources', [])
        
        summary = {
            'integration_level': 'high' if len(data_sources) >= 3 else 'medium' if len(data_sources) >= 2 else 'basic',
            'data_coverage': {
                'mastery_prediction': 'AFM_mastery_prediction' in data_sources,
                'visual_analysis': 'multimodal_analysis' in data_sources,
                'cognitive_diagnosis': 'cognitive_diagnosis' in data_sources
            },
            'confidence_level': self.calculate_confidence_level(result),
            'recommendations_basis': data_sources
        }
        
        return summary
    
    def calculate_confidence_level(self, result):
        """计算路径规划的置信度"""
        confidence_score = 0.5  # 基础分数
        
        # AFM预测可用性加分
        if result.get('afm_analysis', {}).get('reliability') == 'high':
            confidence_score += 0.25
        
        # 多模态分析加分
        if result.get('multimodal_insights', {}).get('visual_elements_detected'):
            confidence_score += 0.15
        
        # 认知诊断可靠性加分
        if result.get('diagnosis_insights', {}).get('diagnostic_reliability') == 'high':
            confidence_score += 0.1
        
        confidence_score = min(1.0, confidence_score)
        
        if confidence_score >= 0.8:
            return 'very_high'
        elif confidence_score >= 0.65:
            return 'high'
        elif confidence_score >= 0.5:
            return 'medium'
        else:
            return 'low'

# 继续在enhanced_path_planning.py中添加工具接口
@tool
def generate_enhanced_learning_path(student_id: str, problem_id: str = None, 
                                  multimodal_data_json: str = "", 
                                  diagnosis_data_json: str = "",
                                  learning_goals: str = "基于综合分析提升学习效果",
                                  target_improvement: float = 0.2,
                                  time_weeks: int = 4) -> str:
    """
    生成集成AFM模型和多智能体数据的增强学习路径
    
    这个工具整合了：
    1. 训练好的掌握度感知AFM模型（75.8%准确率）
    2. 多模态图像分析数据
    3. 认知诊断分析结果
    4. 个性化学习策略
    
    Args:
        student_id: 学生ID
        problem_id: 题目ID（可选）
        multimodal_data_json: 多模态分析数据（JSON字符串）
        diagnosis_data_json: 认知诊断数据（JSON字符串）
        learning_goals: 学习目标描述
        target_improvement: 目标提升幅度（0-1）
        time_weeks: 学习时间（周）
    
    Returns:
        完整的增强学习路径规划（JSON字符串）
    """
    try:
        from . import get_planner
        planner = get_planner()
        
        # 解析输入数据
        multimodal_data = None
        if multimodal_data_json:
            try:
                multimodal_data = json.loads(multimodal_data_json)
            except:
                logger.warning("多模态数据解析失败，忽略该数据")
        
        diagnosis_data = None
        if diagnosis_data_json:
            try:
                diagnosis_data = json.loads(diagnosis_data_json)
            except:
                logger.warning("认知诊断数据解析失败，忽略该数据")
        
        # 生成增强学习路径
        result = planner.generate_enhanced_learning_path(
            student_id=int(student_id),
            problem_id=problem_id,
            multimodal_data=multimodal_data,
            diagnosis_data=diagnosis_data,
            target_improvement=target_improvement,
            time_weeks=time_weeks
        )
        
        result['learning_goals'] = learning_goals
        result['tool_version'] = 'enhanced_v1.0'
        result['integration_type'] = 'multi_agent_afm_fusion'
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            'error': str(e),
            'status': 'failed',
            'student_id': student_id,
            'problem_id': problem_id,
            'message': '增强学习路径生成失败，请检查输入参数'
        }
        logger.error(f"增强学习路径生成失败: {e}")
        return json.dumps(error_result, ensure_ascii=False, indent=2)
