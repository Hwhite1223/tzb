# 文件路径: .coding/dkg_skills.py
import requests
import json

DKG_API_BASE = "http://127.0.0.1:5000/api"

def collect_dkg_data(student_id: str, skill_id: str) -> str:
    """
    从DKG系统中收集关于指定学生和技能的所有结构化信息。
    包括学生画像、技能详情和相关题目。
    返回一个包含所有信息的JSON字符串。
    """
    # ... (您之前的函数代码保持不变) ...
    try:
        # ... (您之前的函数代码) ...
        student_profile = requests.get(f"{DKG_API_BASE}/student/{student_id}/profile").json()
        problem_details = requests.get(f"{DKG_API_BASE}/problem/{skill_id}/details").json()
        similar_problems = requests.get(f"{DKG_API_BASE}/problem/{skill_id}/similar").json()

        skill_id = problem_details.get("skill_id")
        similar_skills = []
        if skill_id:
            similar_skills = requests.get(f"{DKG_API_BASE}/skill/{skill_id}/similar").json()

        comprehensive_data = {
            "status": "success",
            "student_profile": student_profile,
            "problem_details": problem_details,
            "similar_problems": similar_problems,
            "similar_skills": similar_skills
        }
        return json.dumps(comprehensive_data, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False, indent=2)

# 添加一个测试块，方便您独立测试这个文件
if __name__ == '__main__':
    # 替换为有效的测试ID
    test_student_id = "73963"
    test_problem_id = "85"
    print(collect_dkg_data(test_student_id, test_problem_id))