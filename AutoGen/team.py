import asyncio
from autogenstudio.teammanager import TeamManager

async def run_stream():
    """
    异步运行团队管理器，处理任务并返回结果流。
    """
    print("--- 正在初始化 TeamManager... ---")
    tm = TeamManager()
    
    # 任务和配置文件路径
    task_prompt = "请各位智能体对学生ID \"90208\" 在题目ID \"75631\" 上的学习交互进行一次完整的多维度分析。"
    config_path = "team.json" # 确保team.json和这个脚本在同一个目录下
    
    print(f"--- 开始执行任务: {task_prompt} ---")
    
    # 【核心】使用 await 来“等待”异步任务的完成
    result_stream = await tm.run(task=task_prompt, team_config=config_path)
    
    print("--- 任务执行完成 ---")
    return result_stream

# 【核心】这是主程序的入口
if __name__ == "__main__":
    # 使用 asyncio.run() 来启动并运行我们的异步函数
    # 它会自动处理事件循环的创建和销毁
    final_result = asyncio.run(run_stream())
    
    # 打印最终的返回结果
    print("\n--- 最终返回结果 ---")
    print(final_result)