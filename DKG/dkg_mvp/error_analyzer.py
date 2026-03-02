# dkg_mvp/error_analyzer.py

import pandas as pd
import os
import yaml
import json
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
from llm_handler import LLMHandler
from utils.logger_setup import setup_loggers
import logging
import warnings

# 忽略Pandas在DataFrame切片上操作时可能产生的无害警告
warnings.filterwarnings('ignore', category=pd.errors.SettingWithCopyWarning)

class RichBehaviorAnalyzer:
    """
    使用LLM对学生的学习行为进行离线、深度、多维度的分析。
    分析所有交互记录（正确和错误），提取错误类型、猜测行为、坚持性、好奇心等特征。
    """
    def __init__(self, config_path='../configs/model_config.yaml'):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.join(current_dir, '..')
        config_path = os.path.join(project_root, 'configs', 'model_config.yaml')

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.llm_handler = LLMHandler(config_path)
        self.dataset_dir = os.path.join(project_root, self.config['raw_data_dir'].strip('/'))
        self.processed_dir = os.path.join(project_root, self.config['processed_data_dir'].strip('/'))
        os.makedirs(self.processed_dir, exist_ok=True)
        self.logger = logging.getLogger('llm_io')
        
        try:
            answers_path = os.path.join(self.processed_dir, 'problem_answers_inferred.csv')
            answers_df = pd.read_csv(answers_path)
            self.answer_map = pd.Series(answers_df.correct_answer.values, index=answers_df.problem_id.astype(str)).to_dict()
            logging.getLogger().info(f"成功加载 {len(self.answer_map)} 条推断出的正确答案。")
        except FileNotFoundError:
            logging.getLogger().error("错误：找不到 `problem_answers_inferred.csv`！请先运行 `answer_extractor.py`。")
            self.answer_map = {}

        self.analysis_prompt_template = """
        你是一位极其细致和专业的数学老师，正在分析学生的学习行为。
        你的任务是基于提供的所有行为数据，对这次交互进行多维度、深层次的分析。

        # 交互背景
        - **考察技能**: "{skill_name}"
        - **题目类型**: "{answer_type}"

        # 核心作答数据
        - **标准答案**: "{correct_answer}"
        - **学生答案**: "{student_answer}"
        - **答题结果**: {result_text}

        # 关键行为数据
        - **答题耗时 (毫秒)**: {time_spent_ms}
        - **在本题上的尝试次数**: {attempt_count}
        - **在本题上的求助次数 (提示)**: {hint_count} / {hint_total}

        # 分析任务
        请基于以上所有信息，完成以下分析，并严格按照JSON格式返回你的结果：
        {{
          "error_type": "（如果答错，从 [CONCEPT_CONFUSION, CALCULATION_ERROR, SIGN_ERROR, FORMAT_ERROR, OTHER] 中选择一个最可能的【根本错误原因】；如果答对，则为 'NONE'）",
          "is_guessing": "（从 ['YES', 'NO', 'FAILED'] 中选择。YES=答对但时间极短或答案明显是猜的；NO=有明显思考过程；FAILED=答错了，无法判断是否猜测）",
          "perseverance_level": "（根据尝试次数和求助次数，从 ['HIGH', 'MEDIUM', 'LOW'] 中选择。多次尝试为HIGH；稍作尝试为MEDIUM；首次失败就放弃或大量求助为LOW）",
          "curiosity_level": "（根据求助行为和尝试模式，从 ['HIGH', 'MEDIUM', 'LOW'] 中选择。主动求助且尝试理解为HIGH；偶尔求助为MEDIUM；不求助或盲目求助为LOW）"
        }}
        """

    def analyze_single_interaction(self, interaction_row):
        """分析单个交互记录（包括正确和错误的）"""
        problem_id_str = str(interaction_row['problem_id'])
        correct_answer = self.answer_map.get(problem_id_str, "（未知）")
        is_correct = interaction_row['correct'] == 1
        
        # 预先计算结果文本，避免f-string中的引号冲突
        result_text = "正确" if is_correct else "错误"
            
        prompt = self.analysis_prompt_template.format(
            skill_name=interaction_row.get('skill_name', 'N/A'),
            answer_type=interaction_row.get('answer_type', 'N/A'),
            student_answer=str(interaction_row.get('answer_text', '')),
            correct_answer=str(correct_answer),
            result_text=result_text,
            time_spent_ms=interaction_row.get('ms_first_response', -1),
            attempt_count=interaction_row.get('attempt_count', -1),
            hint_count=interaction_row.get('hint_count', -1),
            hint_total=interaction_row.get('hint_total', -1)
        )
        
        return self.llm_handler.get_structured_completion(
            prompt,
            prompt_for=f"order_id {interaction_row['order_id']}"
        )

    def run_analysis(self):
        main_logger = logging.getLogger()
        if not self.answer_map:
            main_logger.error("无法执行错误分析，因为缺少正确答案数据。")
            return

        log_path = os.path.join(self.dataset_dir, 'log79021.csv')
        skill_path = os.path.join(self.dataset_dir, 'builder_skill.csv')
        
        log_df = pd.read_csv(log_path, low_memory=False)
        skill_df = pd.read_csv(skill_path)

        main_logger.info("正在检查数据结构...")
        
        # 检查log_df是否已经包含skill_name列
        if 'skill_name' in log_df.columns:
            main_logger.info("log_df已包含skill_name列，无需合并")
            merged_df = log_df.copy()
        else:
            main_logger.info("log_df不包含skill_name列，正在合并...")
            # 数据清洗和类型统一
            log_df.dropna(subset=['skill_id'], inplace=True)
            skill_df.dropna(subset=['skill_id'], inplace=True)
            
            try:
                log_df['skill_id'] = log_df['skill_id'].astype(int)
                skill_df['skill_id'] = skill_df['skill_id'].astype(int)
            except (ValueError, TypeError) as e:
                main_logger.error(f"转换skill_id为整数时出错: {e}")
                return
                
            merged_df = log_df.merge(skill_df, on='skill_id', how='left')
            
            if 'skill_name' not in merged_df.columns:
                main_logger.error("合并失败：'skill_name'列未能成功合并！")
                return
        
        # 清洗其他可能为空的列
        merged_df['skill_name'].fillna('Unknown Skill', inplace=True)
        merged_df['answer_text'].fillna('', inplace=True)
        merged_df['answer_type'].fillna('unknown', inplace=True)

        # 分析所有交互记录（不只是错误记录）
        analysis_df = merged_df.copy()
        
        main_logger.info(f"共找到 {len(analysis_df)} 条交互记录用于分析。")
        if analysis_df.empty:
            main_logger.warning("没有有效的交互记录可供分析。")
            return
            
        results = []
        with ThreadPoolExecutor(max_workers=75) as executor:
            future_to_row = {
                executor.submit(self.analyze_single_interaction, row.to_dict()): row 
                for index, row in analysis_df.iterrows()
            }
            
            for future in tqdm(as_completed(future_to_row), total=len(analysis_df), desc="使用LLM深度分析学习行为"):
                row = future_to_row[future]
                try:
                    analysis_result = future.result()
                    if isinstance(analysis_result, dict) and 'error' not in analysis_result:
                        analysis_result['order_id'] = row['order_id']
                        results.append(analysis_result)
                    else:
                        main_logger.error(f"order_id {row['order_id']}返回错误结果: {analysis_result}")
                        results.append({'order_id': row['order_id'], 'error': 'LLM_ERROR', 'details': str(analysis_result)})
                except Exception as e:
                    main_logger.error(f"order_id {row['order_id']}任务失败: {e}")
                    results.append({'order_id': row['order_id'], 'error': 'TASK_FAILED'})

        result_df = pd.DataFrame(results)
        save_path = os.path.join(self.processed_dir, 'rich_behavior_analysis.csv')
        result_df.to_csv(save_path, index=False)
        main_logger.info(f"深度学习行为分析完成！结果已保存到 {save_path}")

if __name__ == '__main__':
    setup_loggers(['llm_io'])  # 行为分析器只需要LLM日志
    analyzer = RichBehaviorAnalyzer()
    analyzer.run_analysis()