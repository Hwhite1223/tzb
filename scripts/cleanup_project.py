#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EduBrain项目整理脚本
自动清理冗余文件，重组目录结构
"""

import os
import shutil
import glob
from pathlib import Path
import json
from datetime import datetime

class ProjectCleaner:
    """项目清理器"""
    
    def __init__(self, project_root="."):
        self.project_root = Path(project_root)
        self.backup_dir = None
        
    def create_backup(self):
        """创建项目备份"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.backup_dir = self.project_root.parent / f"EduBrain_backup_{timestamp}"
        
        print(f"创建备份到: {self.backup_dir}")
        shutil.copytree(self.project_root, self.backup_dir, 
                       ignore=shutil.ignore_patterns('*.pyc', '__pycache__', '.git', 'wandb'))
        print("✅ 备份完成")
    
    def clean_temp_files(self):
        """清理临时文件"""
        print("🧹 清理临时文件...")
        
        # 清理Python缓存文件
        for pattern in ['**/*.pyc', '**/__pycache__']:
            for file_path in self.project_root.glob(pattern):
                if file_path.is_file():
                    file_path.unlink()
                    print(f"删除文件: {file_path}")
                elif file_path.is_dir():
                    shutil.rmtree(file_path)
                    print(f"删除目录: {file_path}")
        
        # 清理日志文件
        for pattern in ['**/*.log', '**/training.log']:
            for file_path in self.project_root.glob(pattern):
                if file_path.is_file():
                    file_path.unlink()
                    print(f"删除日志: {file_path}")
        
        # 清理旧的wandb运行记录（保留最新5个）
        wandb_dir = self.project_root / "wandb"
        if wandb_dir.exists():
            offline_runs = list(wandb_dir.glob("offline-run-*"))
            if len(offline_runs) > 5:
                # 按修改时间排序，删除旧的
                offline_runs.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                for old_run in offline_runs[5:]:
                    shutil.rmtree(old_run)
                    print(f"删除旧wandb运行: {old_run}")
        
        print("✅ 临时文件清理完成")
    
    def identify_duplicate_files(self):
        """识别重复文件"""
        print("🔍 识别重复文件...")
        
        duplicates = {
            'AFM模型文件': [],
            'Q矩阵文件': [],
            '配置文件': [],
            '训练脚本': []
        }
        
        # 查找AFM模型文件
        afm_models = list(self.project_root.glob("**/afm_model*.pth"))
        if len(afm_models) > 1:
            duplicates['AFM模型文件'] = afm_models
        
        # 查找Q矩阵文件
        q_matrices = list(self.project_root.glob("**/q_matrix*"))
        if len(q_matrices) > 1:
            duplicates['Q矩阵文件'] = q_matrices
        
        # 查找配置文件
        configs = list(self.project_root.glob("**/config.py"))
        if len(configs) > 1:
            duplicates['配置文件'] = configs
        
        # 查找训练脚本
        train_scripts = list(self.project_root.glob("**/run*.py"))
        if len(train_scripts) > 1:
            duplicates['训练脚本'] = train_scripts
        
        # 报告重复文件
        for category, files in duplicates.items():
            if files:
                print(f"\n📁 {category}:")
                for i, file_path in enumerate(files):
                    size = file_path.stat().st_size if file_path.exists() else 0
                    mtime = datetime.fromtimestamp(file_path.stat().st_mtime) if file_path.exists() else "N/A"
                    print(f"  {i+1}. {file_path} (大小: {size} bytes, 修改时间: {mtime})")
        
        return duplicates
    
    def create_new_structure(self):
        """创建新的目录结构"""
        print("📁 创建新目录结构...")
        
        new_dirs = [
            "data/datasets",
            "data/processed", 
            "data/results",
            "cognitive_diagnosis/models/orcdf",
            "cognitive_diagnosis/models/ncdm",
            "cognitive_diagnosis/utils",
            "recommendation/models/afm",
            "recommendation/integration",
            "recommendation/evaluation",
            "path_planning/algorithms",
            "path_planning/dependency",
            "path_planning/optimization",
            "simulation/environments",
            "simulation/agents",
            "web_platform/backend",
            "web_platform/frontend",
            "utils",
            "docs/api",
            "docs/tutorials",
            "experiments/cognitive_diagnosis",
            "experiments/recommendation",
            "experiments/integration",
            "configs/model_configs",
            "configs/data_configs",
            "scripts",
            "tests/unit",
            "tests/integration"
        ]
        
        for dir_path in new_dirs:
            full_path = self.project_root / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            print(f"创建目录: {dir_path}")
        
        print("✅ 新目录结构创建完成")
    
    def move_files_to_new_structure(self):
        """将文件移动到新结构"""
        print("📦 重组文件结构...")
        
        # 移动规则
        move_rules = [
            # 数据集
            ("datasets", "data/datasets"),
            
            # 认知诊断
            ("inscd", "cognitive_diagnosis/models/inscd"),
            ("exp_orcdf.py", "cognitive_diagnosis/train_orcdf.py"),
            
            # 推荐系统
            ("AFM", "recommendation/models/afm_original"),
            ("AFM_szy", "recommendation/models/afm_improved"),
            
            # 路径规划
            ("knowledge_dependency_mining.py", "path_planning/dependency/mining.py"),
            ("knowledge_dependency_results.*", "path_planning/dependency/"),
            
            # 仿真
            ("EduSim", "simulation/environments/EduSim"),
            ("LearningPathSimulator", "simulation/LearningPathSimulator"),
            
            # Web平台
            ("design_platform", "web_platform"),
            
            # 文档
            ("*.md", "docs/"),
            ("docs", "docs/original"),
        ]
        
        for source_pattern, target_dir in move_rules:
            self._move_files(source_pattern, target_dir)
        
        print("✅ 文件重组完成")
    
    def _move_files(self, source_pattern, target_dir):
        """移动文件的辅助方法"""
        target_path = self.project_root / target_dir
        target_path.mkdir(parents=True, exist_ok=True)
        
        # 处理通配符模式
        if '*' in source_pattern:
            for source_file in self.project_root.glob(source_pattern):
                if source_file.exists() and source_file != target_path:
                    try:
                        shutil.move(str(source_file), str(target_path))
                        print(f"移动: {source_file} -> {target_path}")
                    except Exception as e:
                        print(f"移动失败: {source_file} -> {target_path}, 错误: {e}")
        else:
            source_path = self.project_root / source_pattern
            if source_path.exists():
                try:
                    if source_path.is_file():
                        # 如果目标是文件名，直接移动
                        if target_dir.endswith('.py'):
                            target_file = self.project_root / target_dir
                            target_file.parent.mkdir(parents=True, exist_ok=True)
                            shutil.move(str(source_path), str(target_file))
                        else:
                            shutil.move(str(source_path), str(target_path))
                    else:
                        # 目录移动
                        final_target = target_path / source_path.name
                        if not final_target.exists():
                            shutil.move(str(source_path), str(target_path))
                        else:
                            print(f"目标已存在，跳过: {final_target}")
                    print(f"移动: {source_path} -> {target_path}")
                except Exception as e:
                    print(f"移动失败: {source_path} -> {target_path}, 错误: {e}")
    
    def create_init_files(self):
        """创建__init__.py文件"""
        print("📝 创建__init__.py文件...")
        
        init_dirs = [
            "cognitive_diagnosis",
            "cognitive_diagnosis/models",
            "recommendation",
            "recommendation/models",
            "path_planning",
            "simulation",
            "utils"
        ]
        
        for dir_path in init_dirs:
            init_file = self.project_root / dir_path / "__init__.py"
            if not init_file.exists():
                init_file.touch()
                print(f"创建: {init_file}")
        
        print("✅ __init__.py文件创建完成")
    
    def generate_cleanup_report(self):
        """生成清理报告"""
        report = {
            "cleanup_time": datetime.now().isoformat(),
            "backup_location": str(self.backup_dir) if self.backup_dir else None,
            "actions_performed": [
                "清理临时文件",
                "识别重复文件", 
                "创建新目录结构",
                "重组文件结构",
                "创建__init__.py文件"
            ],
            "new_structure": {
                "data": "数据相关文件",
                "cognitive_diagnosis": "认知诊断模块",
                "recommendation": "推荐系统模块", 
                "path_planning": "路径规划模块",
                "simulation": "仿真环境模块",
                "web_platform": "Web平台模块",
                "utils": "通用工具模块",
                "docs": "文档",
                "experiments": "实验脚本",
                "configs": "配置文件",
                "scripts": "工具脚本",
                "tests": "测试代码"
            }
        }
        
        report_file = self.project_root / "CLEANUP_REPORT.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 清理报告已保存到: {report_file}")
        return report

def main():
    """主函数"""
    print("🚀 开始EduBrain项目整理...")
    
    cleaner = ProjectCleaner()
    
    # 创建备份
    cleaner.create_backup()
    
    # 清理临时文件
    cleaner.clean_temp_files()
    
    # 识别重复文件
    duplicates = cleaner.identify_duplicate_files()
    
    # 询问是否继续重组
    response = input("\n是否继续进行文件重组？这将改变项目结构 (y/N): ")
    if response.lower() in ['y', 'yes']:
        # 创建新结构
        cleaner.create_new_structure()
        
        # 移动文件
        cleaner.move_files_to_new_structure()
        
        # 创建__init__.py文件
        cleaner.create_init_files()
        
        # 生成报告
        report = cleaner.generate_cleanup_report()
        
        print("\n🎉 项目整理完成！")
        print(f"📋 备份位置: {cleaner.backup_dir}")
        print("📋 清理报告: CLEANUP_REPORT.json")
    else:
        print("❌ 文件重组已取消")
    
    print("\n✅ 项目整理脚本执行完成")

if __name__ == "__main__":
    main()
