# dkg_mvp/answer_extractor.py

import pandas as pd
import os
import yaml
from tqdm import tqdm
import warnings

# 忽略Pandas的SettingWithCopyWarning，因为我们明确知道我们在做什么
warnings.filterwarnings('ignore', category=pd.errors.SettingWithCopyWarning)

class AnswerExtractor:
    """
    从学生交互日志中，通过统计正确答案来推断每道题的标准答案。
    """
    def __init__(self, config_path='../configs/model_config.yaml'):
        # 自动计算配置文件的绝对路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.join(current_dir, '..')
        config_path = os.path.join(project_root, 'configs', 'model_config.yaml')
        
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.dataset_dir = os.path.join(project_root, self.config['raw_data_dir'].strip('/'))
        self.output_dir = os.path.join(project_root, self.config['processed_data_dir'].strip('/'))
        os.makedirs(self.output_dir, exist_ok=True)
        print("AnswerExtractor initialized.")

    def run_extraction(self):
        """
        执行答案提取和保存的完整流程。
        """
        print("开始从所有日志文件中推断标准答案...")
        
        # 加载项目中的所有相关日志文件
        log_files = [
            'log79021.csv', 
            'builder_top100.csv', 
            'skill_builder_data_filter15.csv',
            'assistments_filtered.csv' # 也包含它，以获得最全的数据
        ]
        
        all_logs = []
        for file_name in log_files:
            path = os.path.join(self.dataset_dir, file_name)
            if os.path.exists(path):
                try:
                    all_logs.append(pd.read_csv(path, low_memory=False))
                    print(f"成功加载: {file_name}")
                except Exception as e:
                    print(f"加载 {file_name} 失败: {e}")
        
        if not all_logs:
            print("错误：在 'dataset/clear_dataset/' 目录下找不到任何可用的日志文件！")
            return

        df = pd.concat(all_logs, ignore_index=True)
        print(f"所有日志文件已合并，总交互记录数: {len(df)}")
        
        # 筛选出所有正确作答的、且有答案文本的记录
        correct_df = df[(df['correct'] == 1) & (df['answer_text'].notna())].copy()
        
        if correct_df.empty:
            print("错误：数据中没有找到任何有效的正确作答记录。")
            return
            
        print(f"找到 {len(correct_df)} 条有效的正确作答记录。开始统计...")
        
        # 统计每个题目下，每个正确答案出现的次数
        answer_counts = correct_df.groupby(['problem_id', 'answer_text']).size().reset_index(name='counts')
        
        # 高效地找到每个题目下出现次数最多的那个答案
        # 通过按counts降序排序，然后对problem_id去重（保留第一个，也就是最大的）
        inferred_answers = answer_counts.sort_values('counts', ascending=False).drop_duplicates('problem_id')
        
        final_answers = inferred_answers[['problem_id', 'answer_text']]
        final_answers.rename(columns={'answer_text': 'correct_answer'}, inplace=True)
        
        # 确保ID是整数
        final_answers['problem_id'] = final_answers['problem_id'].astype(int)
        
        save_path = os.path.join(self.output_dir, 'problem_answers_inferred.csv')
        
        final_answers.to_csv(save_path, index=False)
        print(f"\n推断完成！共为 {len(final_answers)} 道题目生成了标准答案。")
        print(f"结果已保存到: {save_path}")

if __name__ == '__main__':
    extractor = AnswerExtractor()
    extractor.run_extraction()