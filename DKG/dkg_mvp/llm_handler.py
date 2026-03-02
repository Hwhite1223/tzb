# dkg_mvp/llm_handler.py

import os
import yaml
import json
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_random_exponential
from dotenv import load_dotenv
import logging

# 加载环境变量
load_dotenv()
API_KEY = os.environ.get("DEEPSEEK_API_KEY")
if not API_KEY:
    logging.warning("关键警告：未找到环境变量 DEEPSEEK_API_KEY。请在项目根目录创建.env文件并定义。")

class LLMHandler:
    """
    大语言模型交互处理器 (V3.0 - 官方JSON模式最终版)
    """
    def __init__(self, config_path=None, logger_name='llm_io'):
        if config_path is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.join(current_dir, '..')
            config_path = os.path.join(project_root, 'configs', 'model_config.yaml')

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.client = OpenAI(api_key=API_KEY, base_url=self.config['deepseek_api_base']) if API_KEY else None
        self.model_name = self.config['deepseek_model_name']
        self.logger = logging.getLogger(logger_name)  # 允许指定不同的logger

    @retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(3))
    def get_structured_completion(self, prompt: str, prompt_for: str) -> dict:
        """
        一个通用的、健壮的API调用函数，使用官方JSON模式。
        """
        if not self.client:
            return {"error": "CLIENT_NOT_CONFIGURED"}
        
        try:
            # --- 核心修改：严格遵循官方文档 ---
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    # system prompt可以用来提供全局指令和JSON格式示例
                    {"role": "system", "content": "You are a helpful assistant designed to output JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=512,  # 确保有足够空间生成完整的JSON
                response_format={'type': 'json_object'} # 强制启用JSON模式
            )
            
            content = response.choices[0].message.content
            
            # 官方文档提示，即使在JSON模式下也可能返回空内容，我们需要处理这个边缘情况
            if not content:
                error_message = f"API为 '{prompt_for}' 返回了空内容。"
                self.logger.error(error_message)
                return {"error": "EMPTY_RESPONSE"}

            # 现在我们可以非常自信地直接解析了
            parsed_json = json.loads(content)
            
            # 将输入和输出一起记录，避免多线程环境下的日志交错
            log_entry = {
                'prompt_for': prompt_for,
                'input': prompt,
                'output': parsed_json
            }
            # 直接传递字典给logger，让formatter处理格式化
            self.logger.info(json.dumps(log_entry, ensure_ascii=False))
            
            return parsed_json

        except json.JSONDecodeError as e:
            # 这是一个兜底的异常处理，理论上在JSON模式下很少发生
            error_message = f"即使在JSON模式下，API响应仍然无法解析为JSON: {content}, 错误: {e}"
            self.logger.error(error_message)
            return {"error": "JSON_PARSE_FAILED_DESPITE_MODE", "raw_response": content}
        except Exception as e:
            error_message = f"API调用失败: {e}"
            self.logger.error(error_message)
            return {"error": "API_ERROR", "details": str(e)}

    def generate_description_for_skill(self, skill_name: str) -> dict:
        """
        为技能生成丰富的描述信息
        """
        prompt = f"""
        你是一位教育智能体。请为数学技能"{skill_name}"生成详细的描述信息。

        请返回JSON格式的结果，包含以下字段：
        {{
            "skill_name": "技能名称（保持原文）",
            "definition": "该技能的详细定义和说明",
            "example": "一个具体的例子或应用场景"
        }}
        """
        
        return self.get_structured_completion(prompt, f"skill_description_{skill_name}")