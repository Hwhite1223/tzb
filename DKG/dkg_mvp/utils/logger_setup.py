# dkg_mvp/utils/logger_setup.py

import logging
import os
import sys
from datetime import datetime

# 自定义一个格式器，适应新的统一日志格式
class ConversationalFormatter(logging.Formatter):
    def format(self, record):
        # 线程安全的格式化器实现
        separator = "=" * 80
        timestamp = self.formatTime(record, self.datefmt)
        
        # 尝试解析JSON并重新格式化以提高可读性
        try:
            import json
            # 获取实际的消息内容
            message_content = record.getMessage()
            # 如果message是JSON字符串，重新格式化它
            if message_content.strip().startswith('{'):
                parsed = json.loads(message_content)
                
                # 特殊处理input字段，让它也有更好的格式
                if 'input' in parsed and isinstance(parsed['input'], str):
                    input_text = parsed['input']
                    # 尝试解析input为JSON
                    try:
                        input_json = json.loads(input_text)
                        # 如果是JSON，格式化输出
                        parsed['input'] = input_json
                    except (json.JSONDecodeError, TypeError):
                        # 如果不是JSON，直接处理转义字符并保持原格式
                        formatted_input = input_text.replace('\\n', '\n')
                        formatted_input = formatted_input.replace('\\t', '\t')
                        formatted_input = formatted_input.replace('\\"', '"')
                        formatted_input = formatted_input.replace('\\r', '\r')
                        parsed['input'] = formatted_input
                
                formatted_json = json.dumps(parsed, indent=2, ensure_ascii=False)
                
                # 直接返回格式化后的字符串，不修改 _style._fmt
                return f"{separator}\n{timestamp} - LLM交互记录\n{separator}\n{formatted_json}\n{separator}\n"
            else:
                # 如果不是JSON，使用原始格式
                return f"{separator}\n{timestamp} - LLM交互记录\n{separator}\n{message_content}\n{separator}\n"
        except (json.JSONDecodeError, AttributeError) as e:
            # 如果JSON解析失败，使用原始格式
            message_content = record.getMessage()
            return f"{separator}\n{timestamp} - LLM交互记录\n{separator}\n{message_content}\n{separator}\n"

def setup_loggers(loggers_needed=None):
    """
    配置多个独立的日志记录器 (V5.0 - 按需创建版)
    
    Args:
        loggers_needed (list): 需要创建的日志记录器名称列表
                             可选值: ['llm_io', 'semantic_enrichment', 'gnn_training']
                             如果为None，则创建所有日志记录器（保持向后兼容）
    """
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # 生成时间戳用于文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # 1. 强制静默所有第三方库的非错误日志
    loggers_to_silence = ["openai", "httpx", "httpcore", "urllib3", "sentence_transformers"]
    for logger_name in loggers_to_silence:
        logging.getLogger(logger_name).setLevel(logging.WARNING)
    
    # 2. 配置根Logger (用于控制台简洁输出)
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    if root_logger.hasHandlers():
        root_logger.handlers.clear()
        
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO) 
    console_formatter = logging.Formatter('%(message)s')
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    # 如果没有指定需要的日志记录器，则创建所有（向后兼容）
    if loggers_needed is None:
        loggers_needed = ['llm_io', 'semantic_enrichment', 'gnn_training']

    # 3. 只创建需要的日志记录器
    if 'llm_io' in loggers_needed:
        llm_logger = logging.getLogger('llm_io')
        llm_logger.setLevel(logging.DEBUG) # 捕获所有级别的日志
        llm_logger.propagate = False
        if llm_logger.hasHandlers():
            llm_logger.handlers.clear()

        llm_file_handler = logging.FileHandler(
            os.path.join(log_dir, f'llm_io_{timestamp}.log'), 
            mode='w', encoding='utf-8'
        )
        llm_file_handler.setLevel(logging.DEBUG)
        
        # 使用我们自定义的对话式格式器
        llm_formatter = ConversationalFormatter()
        llm_file_handler.setFormatter(llm_formatter)
        llm_logger.addHandler(llm_file_handler)

    # 4. 配置专门用于语义增强的Logger
    if 'semantic_enrichment' in loggers_needed:
        semantic_logger = logging.getLogger('semantic_enrichment')
        semantic_logger.setLevel(logging.DEBUG)
        semantic_logger.propagate = False
        if semantic_logger.hasHandlers():
            semantic_logger.handlers.clear()

        semantic_file_handler = logging.FileHandler(
            os.path.join(log_dir, f'semantic_enrichment_{timestamp}.log'), 
            mode='w', encoding='utf-8'
        )
        semantic_file_handler.setLevel(logging.DEBUG)
        
        # 为语义增强使用自定义格式器
        semantic_formatter = ConversationalFormatter()
        semantic_file_handler.setFormatter(semantic_formatter)
        semantic_logger.addHandler(semantic_file_handler)

    # 5. 配置GNN训练专用Logger
    if 'gnn_training' in loggers_needed:
        gnn_logger = logging.getLogger('gnn_training')
        gnn_logger.setLevel(logging.INFO)
        gnn_logger.propagate = False
        if gnn_logger.hasHandlers():
            gnn_logger.handlers.clear()

        gnn_file_handler = logging.FileHandler(
            os.path.join(log_dir, f'gnn_training_{timestamp}.log'), 
            mode='w', encoding='utf-8'
        )
        gnn_file_handler.setLevel(logging.INFO)
        
        # GNN训练使用简单格式
        gnn_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        gnn_file_handler.setFormatter(gnn_formatter)
        gnn_logger.addHandler(gnn_file_handler)

    created_loggers = ', '.join(loggers_needed)
    logging.getLogger().info(f"日志系统已配置。创建的日志记录器: {created_loggers}，时间戳: {timestamp}")
    
    return timestamp  # 返回时间戳，方便调用者知道文件名