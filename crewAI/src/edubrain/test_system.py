#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试完整的3智能体认知诊断系统
"""

from cognitive_diagnosis_crew import EduBrainCognitiveDiagnosisSystem
import json

def test_cognitive_diagnosis_system():
    """测试认知诊断系统"""
    try:
        # 初始化系统
        print("🚀 正在初始化EduBrain认知诊断系统...")
        system = EduBrainCognitiveDiagnosisSystem()
        print("✅ 系统初始化成功")
        
        # 测试用例：学生认知诊断和路径规划
        test_data = {
            'student_id': 'test_student_001', 
            'response_history': [
                {'problem_id': 'prob_001', 'skill_id': 'algebra_basic', 'score': 0.8},
                {'problem_id': 'prob_002', 'skill_id': 'geometry_basic', 'score': 0.6},
                {'problem_id': 'prob_003', 'skill_id': 'statistics_basic', 'score': 0.4}
            ],
            'target_skills': ['calculus_basic', 'statistics_intro', 'linear_algebra']
        }
        
        student_id = test_data['student_id']
        print(f"🔍 开始分析学生: {student_id}")
        print(f"📊 历史作答记录: {len(test_data['response_history'])} 题")
        print(f"🎯 目标技能: {', '.join(test_data['target_skills'])}")
        
        # 运行认知诊断
        print("\n" + "="*60)
        print("🧠 开始运行3智能体协作认知诊断...")
        print("="*60)
        
        result = system.run_cognitive_diagnosis(test_data)
        
        print("\n" + "="*60)
        print("✅ 认知诊断完成！")
        print("="*60)
        
        # 输出结果
        print("\n📋 诊断结果:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        return result
        
    except Exception as e:
        print(f"❌ 系统测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_cognitive_diagnosis_system()
