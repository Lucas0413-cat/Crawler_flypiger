# -*- coding: utf-8 -*-
"""
基本功能测试脚本
测试各个模块是否能正常工作
"""

import os
import sys
import tempfile
import shutil
from datetime import datetime

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_utils_module():
    """测试工具模块"""
    print("=== 测试工具模块 ===")
    
    try:
        from utils import (
            validate_file_format, 
            validate_file_content,
            create_output_directory,
            format_file_size,
            validate_config
        )
        
        # 测试文件大小格式化
        print(f"1. 文件大小格式化测试:")
        print(f"   1024 bytes -> {format_file_size(1024)}")
        print(f"   1024*1024 bytes -> {format_file_size(1024*1024)}")
        
        # 测试输出目录创建
        print(f"\n2. 输出目录创建测试:")
        test_dir = create_output_directory("测试关键词", base_dir=tempfile.gettempdir())
        print(f"   创建的目录: {test_dir}")
        print(f"   目录存在: {os.path.exists(test_dir)}")
        
        # 测试配置验证
        print(f"\n3. 配置验证测试:")
        test_config = {
            'keyword': '测试',
            'input_file': 'test.xlsx',
            'output_dir': 'test_output'
        }
        valid, errors = validate_config(test_config)
        print(f"   配置验证结果: {valid}")
        print(f"   错误信息: {errors}")
        
        # 清理测试目录
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)
            
        print("工具模块测试通过 [PASS]")
        return True
        
    except Exception as e:
        print(f"工具模块测试失败: {e}")
        return False

def test_config_manager_module():
    """测试配置管理模块"""
    print("\n=== 测试配置管理模块 ===")
    
    try:
        from config_manager import ConfigManager
        
        # 创建配置管理器
        cm = ConfigManager(app_name="TestTicketCrawler")
        
        print(f"1. 配置目录: {cm.config_dir}")
        print(f"2. 配置文件: {cm.global_config_file}")
        
        # 测试UI设置
        cm.set_ui_setting("test_key", "test_value")
        value = cm.get_ui_setting("test_key")
        print(f"3. UI设置测试: {value}")
        
        # 测试API密钥加密
        test_key = "sk-test123456"
        encrypted = cm.encrypt_api_key(test_key)
        decrypted = cm.decrypt_api_key(encrypted)
        print(f"4. API密钥加密测试:")
        print(f"   原始: {test_key}")
        print(f"   加密: {encrypted}")
        print(f"   解密: {decrypted}")
        print(f"   匹配: {test_key == decrypted}")
        
        # 测试保存配置
        success = cm.save_global_config()
        print(f"5. 保存配置: {success}")
        
        print("配置管理模块测试通过 [PASS]")
        return True
        
    except Exception as e:
        print(f"配置管理模块测试失败: {e}")
        return False

def test_crawler_module():
    """测试爬虫核心模块"""
    print("\n=== 测试爬虫核心模块 ===")
    
    try:
        from crawler.core import TicketCrawler
        
        # 创建测试配置
        test_config = {
            'keyword': '测试',
            'input_file': 'test.xlsx',  # 不存在的文件，用于测试错误处理
            'output_dir': os.path.join(tempfile.gettempdir(), 'test_crawler_output'),
            'scroll_count': 1,
            'screenshot_count': 1,
            'max_urls': 5,
            'batch_size': 2,
            'headless': True,  # 使用无头模式避免打开浏览器
            'enable_llm': False,  # 禁用LLM测试
            'llm_api_key': ''
        }
        
        # 创建爬虫实例
        print(f"1. 创建爬虫实例...")
        crawler = TicketCrawler(test_config)
        
        print(f"2. 测试日志系统...")
        crawler.log("测试日志消息", "INFO")
        
        print(f"3. 测试文件名清理...")
        test_name = "测试<文件名>:包含非法字符"
        cleaned = crawler.sanitize_filename(test_name)
        print(f"   原始: {test_name}")
        print(f"   清理后: {cleaned}")
        
        print(f"4. 测试输出目录创建...")
        print(f"   输出目录: {crawler.output_dir}")
        print(f"   结果目录: {crawler.result_dir}")
        
        # 清理测试目录
        if os.path.exists(test_config['output_dir']):
            shutil.rmtree(test_config['output_dir'])
            
        print("爬虫核心模块测试通过 [PASS]")
        return True
        
    except Exception as e:
        print(f"爬虫核心模块测试失败: {e}")
        return False

def test_ui_module():
    """测试UI模块（基本导入测试）"""
    print("\n=== 测试UI模块 ===")
    
    try:
        # 测试是否能导入UI模块
        import tkinter as tk
        print(f"1. Tkinter可用: {tk.TkVersion}")
        
        # 测试UI类定义
        from main_ui import TicketCrawlerUI
        print(f"2. UI类导入成功")
        
        print("UI模块测试通过 [PASS]")
        return True
        
    except Exception as e:
        print(f"UI模块测试失败: {e}")
        return False

def create_sample_test_file():
    """创建示例测试文件"""
    print("\n=== 创建示例测试文件 ===")
    
    try:
        import pandas as pd
        
        # 创建示例数据
        data = {
            '地点名称': ['测试景点1', '测试景点2', '测试景点3'],
            'URL': [
                'https://traveldetail.fliggy.com/item.htm?id=123',
                'https://traveldetail.fliggy.com/item.htm?id=456',
                'https://traveldetail.fliggy.com/item.htm?id=789'
            ]
        }
        
        df = pd.DataFrame(data)
        
        # 保存到临时文件
        temp_dir = tempfile.gettempdir()
        excel_file = os.path.join(temp_dir, 'test_sample.xlsx')
        csv_file = os.path.join(temp_dir, 'test_sample.csv')
        
        df.to_excel(excel_file, index=False)
        df.to_csv(csv_file, index=False, encoding='utf-8-sig')
        
        print(f"1. 创建Excel示例文件: {excel_file}")
        print(f"2. 创建CSV示例文件: {csv_file}")
        
        # 测试文件验证
        from utils import validate_file_content
        
        valid_excel, msg_excel, df_excel = validate_file_content(excel_file)
        print(f"3. Excel文件验证: {valid_excel}, {msg_excel}")
        
        valid_csv, msg_csv, df_csv = validate_file_content(csv_file)
        print(f"4. CSV文件验证: {valid_csv}, {msg_csv}")
        
        print("示例文件测试通过 [PASS]")
        return True
        
    except Exception as e:
        print(f"创建示例文件失败: {e}")
        return False

def main():
    """主测试函数"""
    # 设置编码以避免Windows控制台问题
    import io
    import sys
    
    # 尝试设置UTF-8编码
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    except:
        pass
    
    print("开始测试飞猪门票爬虫软件基本功能")
    print("=" * 50)
    
    results = []
    
    # 运行各个测试
    results.append(("工具模块", test_utils_module()))
    results.append(("配置管理模块", test_config_manager_module()))
    results.append(("爬虫核心模块", test_crawler_module()))
    results.append(("UI模块", test_ui_module()))
    results.append(("示例文件", create_sample_test_file()))
    
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)
    
    all_passed = True
    for module_name, passed in results:
        # 使用ASCII字符避免编码问题
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{module_name:20} {status}")
        if not passed:
            all_passed = False
    
    print("=" * 50)
    
    if all_passed:
        print("所有基本功能测试通过！")
        print("\n下一步:")
        print("1. 运行 main.py 启动UI界面")
        print("2. 准备包含'地点名称'和'URL'列的Excel/CSV文件")
        print("3. 在UI中输入关键词、选择文件、设置参数")
        print("4. 点击'开始爬取'按钮运行爬虫")
        return 0
    else:
        print("部分测试失败，请检查错误信息")
        return 1

if __name__ == "__main__":
    sys.exit(main())