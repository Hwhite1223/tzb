#!/usr/bin/env python
"""
知擎EduBrain智能诊断系统主程序
基于1.md设计的crewAI多智能体认知诊断系统
"""

import sys
import warnings
import os
from datetime import datetime
from typing import Dict, Any

from edubrain.crew import EduBrainDiagnosisCrew

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

def run_diagnosis(student_id: int, problem_id: int, image_path: str = None) -> Dict[str, Any]:
    """
    运行认知诊断流程
    
    Args:
        student_id: 学生ID
        problem_id: 题目ID  
        image_path: 题目图片路径（可选）
    
    Returns:
        诊断结果字典
    """
    # 构建输入参数
    inputs = {
        'student_id': student_id,
        'problem_id': problem_id,
        'image_path': image_path or f"./problem_images/{problem_id}.png",
        'current_time': datetime.now().isoformat(),
        'problem_text': ""  # 可以从DKG中获取
    }
    
    try:
        # 创建并运行诊断团队
        diagnosis_crew = EduBrainDiagnosisCrew()
        result = diagnosis_crew.crew().kickoff(inputs=inputs)
        
        print(f"\n{'='*50}")
        print("🎯 知擎EduBrain认知诊断完成")
        print(f"{'='*50}")
        print(f"学生ID: {student_id}")
        print(f"题目ID: {problem_id}")
        print(f"诊断时间: {inputs['current_time']}")
        print(f"{'='*50}\n")
        
        return {
            "status": "success",
            "student_id": student_id,
            "problem_id": problem_id,
            "diagnosis_result": result,
            "timestamp": inputs['current_time']
        }
        
    except Exception as e:
        error_result = {
            "status": "error",
            "student_id": student_id,
            "problem_id": problem_id,
            "error_message": str(e),
            "timestamp": inputs['current_time']
        }
        print(f"❌ 诊断过程中发生错误: {e}")
        return error_result


def run_interactive_diagnosis():
    """交互式诊断模式"""
    print("\n🧠 知擎EduBrain智能诊断系统")
    print("="*50)
    print("基于多智能体协作的认知诊断系统")
    print("="*50)
    
    try:
        # 获取用户输入
        student_id = int(input("\n请输入学生ID: "))
        problem_id = int(input("请输入题目ID: "))
        
        image_path = input("请输入图片路径 (可选，按回车跳过): ").strip()
        if not image_path:
            image_path = None
            
        print(f"\n🚀 开始为学生 {student_id} 针对题目 {problem_id} 进行认知诊断...")
        
        # 运行诊断
        result = run_diagnosis(student_id, problem_id, image_path)
        
        # 输出结果
        if result["status"] == "success":
            print("✅ 诊断成功完成！")
            print("\n📋 诊断报告已生成，请查看 diagnosis_report.json 文件")
        else:
            print("❌ 诊断失败，请检查输入参数和系统配置")
            
    except ValueError:
        print("❌ 输入格式错误，请输入有效的数字")
    except KeyboardInterrupt:
        print("\n👋 用户取消操作")
    except Exception as e:
        print(f"❌ 系统错误: {e}")


def run_batch_diagnosis():
    """批量诊断模式（示例）"""
    # 示例诊断任务
    test_cases = [
        {"student_id": 79021, "problem_id": 54023, "image_path": "./test_images/54023.png"},
        {"student_id": 79022, "problem_id": 54024, "image_path": None},
    ]
    
    print("\n🔄 批量诊断模式")
    print(f"准备处理 {len(test_cases)} 个诊断任务...")
    
    results = []
    for i, case in enumerate(test_cases, 1):
        print(f"\n[{i}/{len(test_cases)}] 处理任务: 学生{case['student_id']} - 题目{case['problem_id']}")
        result = run_diagnosis(**case)
        results.append(result)
    
    print("\n📊 批量诊断完成")
    success_count = sum(1 for r in results if r["status"] == "success")
    print(f"成功: {success_count}/{len(test_cases)}")
    
    return results


def run():
    """
    主运行函数 - 支持多种模式
    """
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
        
        if mode == "interactive":
            run_interactive_diagnosis()
        elif mode == "batch":
            run_batch_diagnosis()
        elif mode == "test":
            # 测试模式 - 运行单个示例
            print("🧪 测试模式")
            result = run_diagnosis(79021, 54023)
            print(f"测试结果: {result['status']}")
        else:
            print(f"❌ 未知模式: {mode}")
            print("支持的模式: interactive, batch, test")
    else:
        # 默认交互模式
        run_interactive_diagnosis()


if __name__ == "__main__":
    run()
