#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞猪门票爬虫软件 - 主程序入口
基于"江苏—镇江（OK）/镇江门票爬虫_LLM景点分析版.py"模板
"""

import os
import sys
import traceback
import tkinter as tk

def main():
    """主函数"""
    try:
        # 添加项目路径
        if getattr(sys, 'frozen', False):
            # 如果是打包后的exe
            base_dir = sys._MEIPASS
        else:
            # 如果是开发环境
            base_dir = os.path.dirname(os.path.abspath(__file__))
            
        sys.path.insert(0, base_dir)
        
        # 检查必要的依赖
        check_dependencies()
        
        # 导入主UI
        from main_ui import main as ui_main
        
        # 运行UI
        ui_main()
        
    except ImportError as e:
        # 依赖缺失错误
        error_msg = f"缺少必要的依赖包: {str(e)}\n\n"
        error_msg += "请安装以下依赖:\n"
        error_msg += "pip install selenium pandas openpyxl Pillow requests webdriver-manager\n"
        if "tkinter" in str(e):
            error_msg += "注意: tkinter 通常是Python自带的，如果缺失请重新安装Python并勾选tkinter选项。"
        
        show_error_dialog("依赖缺失", error_msg)
        
    except Exception as e:
        # 记录错误到文件
        error_file = os.path.join(os.path.expanduser('~'), 'ticket_crawler_error.log')
        try:
            with open(error_file, 'w', encoding='utf-8') as f:
                f.write(f"程序启动失败:\n")
                f.write(f"错误类型: {type(e).__name__}\n")
                f.write(f"错误信息: {str(e)}\n")
                f.write(f"堆栈跟踪:\n")
                traceback.print_exc(file=f)
                
            error_msg = f"程序启动失败，错误已保存到:\n{error_file}\n\n错误信息: {str(e)}"
        except:
            error_msg = f"程序启动失败:\n{str(e)}"
            
        show_error_dialog("启动错误", error_msg)

def check_dependencies():
    """检查必要的依赖"""
    required_modules = [
        'tkinter',
        'pandas',
        'selenium',
        'PIL',
        'requests',
        'webdriver_manager',
        'openpyxl'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            if module == 'PIL':
                __import__('PIL.Image')
            elif module == 'webdriver_manager':
                __import__('webdriver_manager.chrome')
            else:
                __import__(module)
        except ImportError:
            missing_modules.append(module)
    
    if missing_modules:
        raise ImportError(f"缺少模块: {', '.join(missing_modules)}")

def show_error_dialog(title, message):
    """显示错误对话框"""
    try:
        # 尝试使用tkinter显示错误对话框
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口
        
        from tkinter import messagebox
        messagebox.showerror(title, message)
        root.destroy()
    except:
        # 如果tkinter也失败，打印到控制台
        print(f"{title}: {message}")
        input("按回车键退出...")
    
    sys.exit(1)

if __name__ == "__main__":
    main()