#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统计项目代码行数工具
使用方法: python count_code_lines.py
"""

import os
from collections import Counter

def count_lines_in_file(file_path):
    """统计单个文件的代码行数（排除空行和注释）"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except Exception:
        return 0, 0, 0  # 代码行, 空行, 注释行
    
    code_lines = 0
    empty_lines = 0
    comment_lines = 0
    
    # 根据文件扩展名设置注释模式
    ext = os.path.splitext(file_path)[1].lower()
    
    # 简单的注释模式识别
    single_line_comment = None
    multi_line_comment_start = None
    multi_line_comment_end = None
    
    if ext in ['.py', '.pyw']:
        single_line_comment = '#'
        multi_line_comment_start = '"""'
        multi_line_comment_end = '"""'
    elif ext in ['.js', '.jsx', '.ts', '.tsx', '.css', '.scss', '.less']:
        single_line_comment = '//'
        multi_line_comment_start = '/*'
        multi_line_comment_end = '*/'
    elif ext in ['.html', '.xml']:
        multi_line_comment_start = '<!--'
        multi_line_comment_end = '-->'
    elif ext in ['.sh', '.bash']:
        single_line_comment = '#'
    
    in_multi_line_comment = False
    
    for line in lines:
        stripped = line.strip()
        
        # 空行
        if not stripped:
            empty_lines += 1
            continue
        
        # 处理多行注释
        if multi_line_comment_start and multi_line_comment_end:
            if in_multi_line_comment:
                comment_lines += 1
                if multi_line_comment_end in stripped:
                    in_multi_line_comment = False
                continue
            
            if multi_line_comment_start in stripped and multi_line_comment_end in stripped:
                comment_lines += 1
                continue
            
            if multi_line_comment_start in stripped:
                comment_lines += 1
                in_multi_line_comment = True
                continue
        
        # 单行注释
        if single_line_comment and stripped.startswith(single_line_comment):
            comment_lines += 1
            continue
        
        # 行中间的注释
        if single_line_comment:
            parts = stripped.split(single_line_comment, 1)
            if len(parts) > 1 and parts[0].strip():
                code_lines += 1
                continue
        
        # 代码行
        code_lines += 1
    
    return code_lines, empty_lines, comment_lines

def main():
    """主函数，遍历项目目录统计代码行数"""
    project_root = os.path.dirname(os.path.abspath(__file__))
    
    # 排除的目录
    exclude_dirs = {
        '__pycache__', 'venv', 'env', '.env', '.git', 'node_modules', 'build', 
        'dist', 'coverage', '.vscode', '.idea', '.pytest_cache', 'htmlcov',
        '.tox', 'docs', 'data', 'results', 'images', 'question'
    }
    
    exclude_exts = {'.pyc', '.pyo', '.so', '.dll', '.exe', '.zip', '.tar.gz', 
                   '.jpg', '.jpeg', '.png', '.gif', '.svg', '.ico', '.md', 
                   '.txt', '.pdf', '.csv', '.xlsx', '.json', '.xml', '.yml', 
                   '.yaml', '.toml', '.ini'}
    
    total_code_lines = 0
    language_stats = Counter()
    
    for root, dirs, files in os.walk(project_root):
        # 过滤排除的目录
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            
            # 跳过排除的文件类型
            if ext in exclude_exts or file.startswith('.'):
                continue
            
            file_path = os.path.join(root, file)
            code_lines, _, _ = count_lines_in_file(file_path)
            
            if code_lines > 0:
                total_code_lines += code_lines
                
                # 按语言分类
                language = 'Other'
                if ext in ['.py', '.pyw']:
                    language = 'Python'
                elif ext in ['.js', '.jsx']:
                    language = 'JavaScript'
                elif ext in ['.ts', '.tsx']:
                    language = 'TypeScript'
                elif ext in ['.css', '.scss', '.less']:
                    language = 'CSS'
                elif ext in ['.html']:
                    language = 'HTML'
                
                language_stats[language] += code_lines
    
    # 打印统计结果
    print("项目代码行数统计结果")
    print("="*50)
    print(f"总代码行数: {total_code_lines}")
    print("\n各语言代码行数:")
    for language, count in language_stats.most_common():
        print(f"{language}: {count} 行")

if __name__ == "__main__":
    main()