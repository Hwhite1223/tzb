"""
EduBrain系统日志记录模块
为每次运行创建独立的日志文件
捕获所有终端输出到日志文件
"""

import os
import logging
import sys
from datetime import datetime
from pathlib import Path
from contextlib import contextmanager
from typing import Optional
import io


class OutputCapture:
    """捕获stdout输出到日志文件的类"""
    
    def __init__(self, log_file_path: Path):
        self.log_file_path = log_file_path
        self.original_stdout = sys.stdout
        self.log_file = None
        
    def __enter__(self):
        # 打开日志文件进行追加
        self.log_file = open(self.log_file_path, 'a', encoding='utf-8')
        # 创建同时输出到控制台和文件的wrapper
        sys.stdout = TeeOutput(self.original_stdout, self.log_file)
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        # 恢复原始stdout
        sys.stdout = self.original_stdout
        if self.log_file:
            self.log_file.close()


class TeeOutput:
    """只捕获实际print()输出到控制台和文件的类"""
    
    def __init__(self, console, file):
        self.console = console
        self.file = file
        
    def write(self, text):
        # 写入控制台（保持原样）
        self.console.write(text)
        self.console.flush()
        
        # 只记录有意义的输出到文件（过滤掉系统级的输出）
        if text.strip() and self.file and not self.file.closed:
            # 过滤掉一些系统级的输出，只记录用户控制台输出
            if self._should_log_to_file(text):
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                try:
                    self.file.write(f"{timestamp} - CONSOLE - {text.rstrip()}\n")
                except (ValueError, OSError):
                    pass
        
        if self.file and not self.file.closed:
            try:
                self.file.flush()
            except (ValueError, OSError):
                pass
    
    def _should_log_to_file(self, text: str) -> bool:
        """判断是否应该记录到文件"""
        # 过滤掉一些不需要记录的输出
        exclude_patterns = [
            '\x1b[',  # ANSI转义序列
            '\033[',  # ANSI转义序列
            'UserWarning',  # 用户警告
            'FutureWarning',  # 未来警告
            'DeprecationWarning',  # 废弃警告
        ]
        
        for pattern in exclude_patterns:
            if pattern in text:
                return False
        
        # 只记录有实际内容的行
        return len(text.strip()) > 0
        
    def flush(self):
        self.console.flush()
        self.file.flush()
    
    def isatty(self):
        """检查是否为终端"""
        return hasattr(self.console, 'isatty') and self.console.isatty()
    
    def __getattr__(self, name):
        """代理其他属性到原始控制台对象"""
        return getattr(self.console, name)


class EduBrainLogger:
    """EduBrain系统专用日志记录器"""
    
    def __init__(self, log_dir: str = "logs", session_name: Optional[str] = None):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # 生成日志文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if session_name:
            log_filename = f"edubrain_{session_name}_{timestamp}.log"
        else:
            log_filename = f"edubrain_run_{timestamp}.log"
        
        self.log_file = self.log_dir / log_filename
        
        # 设置日志记录器
        self.logger = logging.getLogger(f"EduBrain_{timestamp}")
        self.logger.setLevel(logging.INFO)
        
        # 清除已有的处理器
        self.logger.handlers.clear()
        
        # 创建文件处理器
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # 设置日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # 添加处理器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        # 初始化输出捕获
        self.output_capture = None
        
        # 初始化日志
        self.log_system_start()
    
    def start_output_capture(self):
        """开始捕获所有stdout输出"""
        if not self.output_capture:
            self.output_capture = OutputCapture(self.log_file)
            self.output_capture.__enter__()
            self.logger.info("🔄 开始捕获所有终端输出到日志文件")
    
    def stop_output_capture(self):
        """停止捕获stdout输出"""
        if self.output_capture:
            self.output_capture.__exit__(None, None, None)
            self.output_capture = None
            self.logger.info("⏹️ 停止捕获终端输出")
    
    def log_system_start(self):
        """记录系统启动信息"""
        self.logger.info("="*80)
        self.logger.info("🌟 EduBrain 认知诊断系统启动")
        self.logger.info(f"📁 日志文件: {self.log_file}")
        self.logger.info(f"⏰ 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info("="*80)
    
    def log_system_end(self, success: bool = True):
        """记录系统结束信息"""
        status = "✅ 成功完成" if success else "❌ 执行失败"
        self.logger.info("="*80)
        self.logger.info(f"🏁 EduBrain 系统执行结束 - {status}")
        self.logger.info(f"⏰ 结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info(f"📁 完整日志已保存到: {self.log_file}")
        self.logger.info("="*80)
    
    def log_phase(self, phase_name: str, description: str = ""):
        """记录执行阶段"""
        self.logger.info(f"\n🔄 【{phase_name}】{' - ' + description if description else ''}")
        self.logger.info("-" * 60)
    
    def log_agent_action(self, agent_name: str, action: str, details: str = ""):
        """记录智能体行为"""
        self.logger.info(f"🤖 {agent_name}: {action}")
        if details:
            self.logger.info(f"   📝 {details}")
    
    def log_tool_usage(self, tool_name: str, result: str = ""):
        """记录工具使用"""
        self.logger.info(f"🔧 工具调用: {tool_name}")
        if result:
            self.logger.info(f"   📊 结果: {result}")
    
    def log_error(self, error_msg: str, exception: Optional[Exception] = None):
        """记录错误信息"""
        self.logger.error(f"❌ 错误: {error_msg}")
        if exception:
            self.logger.error(f"   📋 异常详情: {str(exception)}")
    
    def log_success(self, message: str):
        """记录成功信息"""
        self.logger.info(f"✅ {message}")
    
    def log_warning(self, message: str):
        """记录警告信息"""
        self.logger.warning(f"⚠️ {message}")
    
    def log_data(self, data_type: str, data_content: str):
        """记录数据信息"""
        self.logger.info(f"📊 {data_type}:")
        # 如果数据内容很长，进行格式化
        if len(data_content) > 200:
            self.logger.info(f"   {data_content[:200]}...")
            self.logger.info(f"   [数据已截断，完整内容请查看完整日志]")
        else:
            self.logger.info(f"   {data_content}")
    
    def info(self, message: str):
        """记录信息"""
        self.logger.info(message)
    
    def error(self, message: str):
        """记录错误"""
        self.logger.error(message)
    
    def warning(self, message: str):
        """记录警告"""
        self.logger.warning(message)


@contextmanager
def create_session_logger(session_name: Optional[str] = None, log_dir: str = "logs", capture_output: bool = True):
    """创建会话日志记录器的上下文管理器，可选择是否捕获所有输出"""
    logger = EduBrainLogger(log_dir=log_dir, session_name=session_name)
    try:
        if capture_output:
            logger.start_output_capture()
        yield logger
        logger.log_system_end(success=True)
    except Exception as e:
        logger.log_error("系统执行过程中发生异常", e)
        logger.log_system_end(success=False)
        raise
    finally:
        if capture_output:
            logger.stop_output_capture()
        # 清理日志处理器
        for handler in logger.logger.handlers:
            handler.close()
        logger.logger.handlers.clear()


def get_latest_log_file(log_dir: str = "logs") -> Optional[Path]:
    """获取最新的日志文件"""
    log_path = Path(log_dir)
    if not log_path.exists():
        return None
    
    log_files = list(log_path.glob("edubrain_*.log"))
    if not log_files:
        return None
    
    # 按修改时间排序，返回最新的
    latest_log = max(log_files, key=lambda f: f.stat().st_mtime)
    return latest_log


def print_latest_log_summary(log_dir: str = "logs", lines: int = 50):
    """打印最新日志的摘要"""
    latest_log = get_latest_log_file(log_dir)
    if not latest_log:
        print("❌ 未找到日志文件")
        return
    
    print(f"📁 最新日志文件: {latest_log}")
    print(f"📊 显示最后 {lines} 行:")
    print("-" * 80)
    
    try:
        with open(latest_log, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            if len(all_lines) <= lines:
                print(''.join(all_lines))
            else:
                print(''.join(all_lines[-lines:]))
    except Exception as e:
        print(f"❌ 读取日志文件失败: {e}")
