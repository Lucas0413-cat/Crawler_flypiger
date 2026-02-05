# -*- coding: utf-8 -*-
"""
飞猪门票爬虫软件 - 主UI界面
基于Tkinter的图形用户界面
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import threading
import time
import json
import pandas as pd
from datetime import datetime

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入工具模块
try:
    from utils import validate_file_format, validate_file_content, create_output_directory
    from config_manager import ConfigManager, ProjectConfig
    from crawler.core import TicketCrawler
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保所有模块文件都存在")

class TicketCrawlerUI:
    def __init__(self, root):
        self.root = root
        self.root.title("飞猪门票爬虫软件 (LLM景点分析版)")
        self.root.geometry("1200x800")
        
        # 设置窗口图标
        self.set_window_icon()
        
        # 初始化变量
        self.is_running = False
        self.is_paused = False
        self.crawler_thread = None
        self.current_progress = 0
        self.total_urls = 0
        self.success_count = 0
        self.fail_count = 0
        self.current_dataframe = None  # 当前加载的DataFrame
        
        # 创建UI组件
        self.create_widgets()
        
        # 加载配置
        self.load_config()
        
        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def set_window_icon(self):
        """设置窗口图标"""
        try:
            # 尝试加载图标文件
            icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass
            
    def create_widgets(self):
        """创建所有UI组件"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 1. 顶部标题
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=3, pady=(0, 10), sticky=(tk.W, tk.E))
        
        ttk.Label(title_frame, text="飞猪门票爬虫软件", font=("微软雅黑", 16, "bold")).pack(side=tk.LEFT)
        ttk.Label(title_frame, text="(LLM景点分析版)", font=("微软雅黑", 12)).pack(side=tk.LEFT, padx=(5, 0))
        
        # 版本标签
        ttk.Label(title_frame, text="v1.0", font=("微软雅黑", 10), foreground="gray").pack(side=tk.RIGHT)
        
        # 2. 左侧配置区域
        config_frame = ttk.LabelFrame(main_frame, text="基本配置", padding="10")
        config_frame.grid(row=1, column=0, padx=(0, 10), sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 关键词输入
        ttk.Label(config_frame, text="关键词:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.keyword_var = tk.StringVar(value="镇江")
        ttk.Entry(config_frame, textvariable=self.keyword_var, width=20).grid(row=0, column=1, pady=(0, 5), sticky=(tk.W, tk.E))
        
        # URL文件选择
        ttk.Label(config_frame, text="URL文件:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.file_path_var = tk.StringVar()
        file_frame = ttk.Frame(config_frame)
        file_frame.grid(row=1, column=1, pady=(0, 5), sticky=(tk.W, tk.E))
        ttk.Entry(file_frame, textvariable=self.file_path_var, width=25).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(file_frame, text="浏览", command=self.browse_file, width=8).pack(side=tk.RIGHT, padx=(5, 0))
        
        # 滚动次数
        ttk.Label(config_frame, text="滚动次数:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.scroll_count_var = tk.IntVar(value=1)
        ttk.Spinbox(config_frame, from_=1, to=10, textvariable=self.scroll_count_var, width=18).grid(row=2, column=1, pady=(0, 5), sticky=tk.W)
        
        # 拍照次数
        ttk.Label(config_frame, text="拍照次数:").grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        self.screenshot_count_var = tk.IntVar(value=1)
        ttk.Spinbox(config_frame, from_=1, to=10, textvariable=self.screenshot_count_var, width=18).grid(row=3, column=1, pady=(0, 5), sticky=tk.W)
        
        # 输出目录
        ttk.Label(config_frame, text="输出目录:").grid(row=4, column=0, sticky=tk.W, pady=(0, 5))
        self.output_dir_var = tk.StringVar()
        ttk.Entry(config_frame, textvariable=self.output_dir_var, state='readonly', width=30).grid(row=4, column=1, pady=(0, 5), sticky=(tk.W, tk.E))
        
        # 更新输出目录
        self.update_output_dir()
        
        # 绑定关键词变化事件
        self.keyword_var.trace_add('write', lambda *args: self.update_output_dir())
        
        # 3. 中间控制按钮区域
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=1, column=1, padx=10, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 按钮框架
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(pady=(0, 10))
        
        self.start_button = ttk.Button(button_frame, text="开始爬取", command=self.start_crawler, width=12)
        self.start_button.pack(side=tk.LEFT, padx=2)
        
        self.pause_button = ttk.Button(button_frame, text="暂停", command=self.pause_crawler, width=10, state=tk.DISABLED)
        self.pause_button.pack(side=tk.LEFT, padx=2)
        
        self.stop_button = ttk.Button(button_frame, text="停止", command=self.stop_crawler, width=10, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=2)
        
        # 其他功能按钮
        util_frame = ttk.Frame(control_frame)
        util_frame.pack(pady=(0, 10))
        
        ttk.Button(util_frame, text="打开结果文件夹", command=self.open_output_dir, width=15).pack(side=tk.LEFT, padx=2)
        ttk.Button(util_frame, text="清空日志", command=self.clear_log, width=10).pack(side=tk.LEFT, padx=2)
        ttk.Button(util_frame, text="保存配置", command=self.save_config, width=10).pack(side=tk.LEFT, padx=2)
        
        # 进度条
        ttk.Label(control_frame, text="进度:").pack(anchor=tk.W)
        self.progress_bar = ttk.Progressbar(control_frame, mode='determinate', length=400)
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))
        
        # 状态标签
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(control_frame, textvariable=self.status_var, font=("微软雅黑", 10)).pack(anchor=tk.W)
        
        # 统计信息
        stats_frame = ttk.Frame(control_frame)
        stats_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.urls_var = tk.StringVar(value="URL总数: 0")
        ttk.Label(stats_frame, textvariable=self.urls_var).pack(side=tk.LEFT, padx=(0, 20))
        
        self.processed_var = tk.StringVar(value="已处理: 0")
        ttk.Label(stats_frame, textvariable=self.processed_var).pack(side=tk.LEFT, padx=(0, 20))
        
        self.success_var = tk.StringVar(value="成功: 0")
        ttk.Label(stats_frame, textvariable=self.success_var).pack(side=tk.LEFT, padx=(0, 20))
        
        self.fail_var = tk.StringVar(value="失败: 0")
        ttk.Label(stats_frame, textvariable=self.fail_var).pack(side=tk.LEFT)
        
        # 4. 右侧高级设置区域
        self.advanced_frame = ttk.LabelFrame(main_frame, text="高级设置", padding="10")
        self.advanced_frame.grid(row=1, column=2, padx=(10, 0), sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # LLM API设置
        ttk.Label(self.advanced_frame, text="LLM API设置", font=("微软雅黑", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(self.advanced_frame, text="API密钥:").grid(row=1, column=0, sticky=tk.W, pady=(0, 3))
        self.api_key_var = tk.StringVar()
        ttk.Entry(self.advanced_frame, textvariable=self.api_key_var, width=25, show="*").grid(row=1, column=1, pady=(0, 3), sticky=(tk.W, tk.E))
        
        ttk.Label(self.advanced_frame, text="API URL:").grid(row=2, column=0, sticky=tk.W, pady=(0, 3))
        self.api_url_var = tk.StringVar(value="https://api.deepseek.com/v1/chat/completions")
        ttk.Entry(self.advanced_frame, textvariable=self.api_url_var, width=25).grid(row=2, column=1, pady=(0, 3), sticky=(tk.W, tk.E))
        
        self.enable_llm_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.advanced_frame, text="启用LLM分析", variable=self.enable_llm_var).grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        # 浏览器设置
        ttk.Label(self.advanced_frame, text="浏览器设置", font=("微软雅黑", 10, "bold")).grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(0, 5))
        
        self.headless_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.advanced_frame, text="无头模式", variable=self.headless_var).grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=(0, 3))
        
        ttk.Label(self.advanced_frame, text="最大URL数:").grid(row=6, column=0, sticky=tk.W, pady=(0, 3))
        self.max_urls_var = tk.IntVar(value=1000)
        ttk.Spinbox(self.advanced_frame, from_=1, to=10000, textvariable=self.max_urls_var, width=10).grid(row=6, column=1, pady=(0, 3), sticky=tk.W)
        
        ttk.Label(self.advanced_frame, text="批量大小:").grid(row=7, column=0, sticky=tk.W, pady=(0, 3))
        self.batch_size_var = tk.IntVar(value=10)
        ttk.Spinbox(self.advanced_frame, from_=1, to=100, textvariable=self.batch_size_var, width=10).grid(row=7, column=1, pady=(0, 3), sticky=tk.W)
        
        # 5. 底部日志区域
        log_frame = ttk.LabelFrame(main_frame, text="日志输出", padding="10")
        log_frame.grid(row=2, column=0, columnspan=3, pady=(10, 0), sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重使日志区域可扩展
        main_frame.rowconfigure(2, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # 日志文本框
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, wrap=tk.WORD, font=("Consolas", 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 添加日志标签
        self.log("飞猪门票爬虫软件已启动", "INFO")
        
    def browse_file(self):
        """浏览文件"""
        filetypes = [
            ("Excel文件", "*.xlsx"),
            ("CSV文件", "*.csv"),
            ("所有文件", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="选择URL文件",
            filetypes=filetypes
        )
        
        if filename:
            self.file_path_var.set(filename)
            # 验证文件
            self.validate_file(filename)
            
    def validate_file(self, filepath):
        """验证文件格式和内容（使用工具模块）"""
        # 验证文件格式
        valid_format, format_msg = validate_file_format(filepath)
        if not valid_format:
            self.log(f"文件格式验证失败: {format_msg}", "ERROR")
            messagebox.showerror("文件格式错误", format_msg)
            return False
        
        # 验证文件内容
        valid_content, content_msg, df = validate_file_content(filepath)
        if not valid_content:
            self.log(f"文件内容验证失败: {content_msg}", "ERROR")
            messagebox.showerror("文件内容错误", content_msg)
            return False
        
        # 文件验证成功
        self.log(f"文件验证成功: {content_msg}", "SUCCESS")
        
        # 更新URL总数
        self.total_urls = len(df)
        self.urls_var.set(f"URL总数: {self.total_urls}")
        
        # 显示文件信息
        file_size = os.path.getsize(filepath)
        file_info = f"文件: {os.path.basename(filepath)}, 大小: {self.format_file_size(file_size)}, 行数: {self.total_urls}"
        self.log(file_info, "INFO")
        
        # 显示列信息
        columns = df.columns.tolist()
        self.log(f"文件列名: {', '.join(columns)}", "INFO")
        
        # 保存DataFrame供后续使用
        self.current_dataframe = df
        
        return True
    
    def format_file_size(self, size_bytes):
        """格式化文件大小"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.2f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.2f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
            
    def update_output_dir(self):
        """更新输出目录（使用工具模块）"""
        keyword = self.keyword_var.get().strip()
        if not keyword:
            keyword = "未命名"
        
        try:
            # 使用工具模块创建输出目录
            output_dir = create_output_directory(keyword, base_dir="Tickets_for_flypig")
            self.output_dir_var.set(output_dir)
            self.log(f"输出目录已更新: {output_dir}", "INFO")
        except Exception as e:
            # 如果工具模块失败，使用备用方法
            self.log(f"使用工具模块创建目录失败: {e}, 使用备用方法", "WARNING")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_dir = os.path.join("Tickets_for_flypig", f"{keyword}_{timestamp}")
            self.output_dir_var.set(output_dir)
        
    def log(self, message, level="INFO"):
        """添加日志到文本框"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 设置颜色
        if level == "INFO":
            color = "black"
            prefix = "[INFO]"
        elif level == "SUCCESS":
            color = "green"
            prefix = "[SUCCESS]"
        elif level == "WARNING":
            color = "orange"
            prefix = "[WARNING]"
        elif level == "ERROR":
            color = "red"
            prefix = "[ERROR]"
        else:
            color = "black"
            prefix = f"[{level}]"
            
        log_entry = f"{timestamp} {prefix} {message}\n"
        
        # 检查log_text是否存在
        if hasattr(self, 'log_text') and self.log_text:
            # 插入到文本框
            self.log_text.insert(tk.END, log_entry)
            
            # 设置标签颜色
            start_index = self.log_text.index("end-2c linestart")
            end_index = self.log_text.index("end-1c")
            
            tag_name = f"tag_{level}_{int(time.time()*1000)}"
            self.log_text.tag_add(tag_name, start_index, end_index)
            self.log_text.tag_config(tag_name, foreground=color)
            
            # 滚动到底部
            self.log_text.see(tk.END)
            
            # 限制日志行数（防止内存占用过大）
            line_count = int(self.log_text.index('end-1c').split('.')[0])
            if line_count > 1000:
                self.log_text.delete(1.0, f"{line_count-500}.0")
        else:
            # 如果log_text不存在，打印到控制台
            print(log_entry.strip())
        
    def start_crawler(self):
        """开始爬取"""
        if self.is_running:
            self.log("爬虫已在运行中", "WARNING")
            return
            
        # 验证输入
        if not self.validate_inputs():
            return
            
        # 更新状态
        self.is_running = True
        self.is_paused = False
        self.start_button.config(state=tk.DISABLED)
        self.pause_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.NORMAL)
        
        # 重置进度和统计
        self.current_progress = 0
        self.success_count = 0
        self.fail_count = 0
        self.progress_bar['value'] = 0
        self.processed_var.set("已处理: 0")
        self.success_var.set("成功: 0")
        self.fail_var.set("失败: 0")
        
        # 创建输出目录
        output_dir = self.output_dir_var.get()
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, "result"), exist_ok=True)
        
        # 在后台线程中运行爬虫
        self.crawler_thread = threading.Thread(target=self.run_crawler, daemon=True)
        self.crawler_thread.start()
        
        self.log("爬虫已启动", "SUCCESS")
        
    def validate_inputs(self):
        """验证输入"""
        # 检查关键词
        keyword = self.keyword_var.get().strip()
        if not keyword:
            messagebox.showerror("错误", "请输入关键词")
            return False
            
        # 检查文件路径
        filepath = self.file_path_var.get()
        if not filepath:
            messagebox.showerror("错误", "请选择URL文件")
            return False
            
        if not os.path.exists(filepath):
            messagebox.showerror("错误", "URL文件不存在")
            return False
            
        # 验证文件
        if not self.validate_file(filepath):
            messagebox.showerror("错误", "URL文件格式不正确")
            return False
            
        return True
        
    def run_crawler(self):
        """运行爬虫（在后台线程中，使用爬虫核心模块）"""
        try:
            # 收集配置参数
            config = self.collect_crawler_config()
            
            # 创建爬虫实例
            self.log(f"初始化爬虫，配置参数: {config['keyword']}, {config['scroll_count']}次滚动, {config['screenshot_count']}次截图", "INFO")
            
            # 创建爬虫实例，传递日志记录器和进度回调
            crawler = TicketCrawler(
                config,
                logger=self.ui_logger,
                progress_callback=self.ui_progress_callback
            )
            
            # 运行爬虫
            self.log(f"开始处理 {self.total_urls} 个URL", "INFO")
            success = crawler.run()
            
            if success:
                self.root.after(0, self.crawler_completed)
            else:
                self.root.after(0, self.crawler_failed, "爬虫运行失败")
                
        except Exception as e:
            self.root.after(0, self.log, f"爬虫运行出错: {str(e)}", "ERROR")
            self.root.after(0, self.crawler_failed, str(e))
    
    def ui_progress_callback(self, progress_data):
        """UI进度回调函数，用于接收爬虫进度更新"""
        # 在主线程中更新UI
        self.root.after(0, self.update_progress_from_crawler, progress_data)
    
    def update_progress_from_crawler(self, progress_data):
        """从爬虫进度数据更新UI"""
        try:
            # 更新进度条
            percent = progress_data.get('percent', 0)
            self.progress_bar['value'] = percent
            
            # 更新状态标签
            current = progress_data.get('current', 0)
            total = progress_data.get('total', self.total_urls)
            successful = progress_data.get('successful', 0)
            failed = progress_data.get('failed', 0)
            
            self.status_var.set(f"正在处理第 {current}/{total} 个URL")
            self.processed_var.set(f"已处理: {current}")
            self.success_var.set(f"成功: {successful}")
            self.fail_var.set(f"失败: {failed}")
            
            # 更新内部状态
            self.current_progress = current
            self.success_count = successful
            self.fail_count = failed
            
        except Exception as e:
            self.log(f"更新进度失败: {e}", "WARNING")
    
    def ui_logger(self, message, level="INFO"):
        """UI日志记录器，用于传递给爬虫模块"""
        # 将爬虫的日志转发到UI
        self.root.after(0, self.log, message, level)
    
    def collect_crawler_config(self):
        """收集爬虫配置"""
        config = {
            'keyword': self.keyword_var.get().strip(),
            'input_file': self.file_path_var.get(),
            'output_dir': self.output_dir_var.get(),
            'scroll_count': int(self.scroll_var.get()),
            'screenshot_count': int(self.screenshot_var.get()),
            'max_urls': int(self.max_urls_var.get()) if self.max_urls_var.get() else 1000,
            'batch_size': 10,
            'request_delay_min': 3,
            'request_delay_max': 6,
            'scroll_delay_min': 0.8,
            'scroll_delay_max': 1.5,
            'headless': self.headless_var.get(),
            'use_user_data': True,
            'enable_llm': self.enable_llm_var.get(),
            'llm_api_key': self.llm_api_key_var.get(),
            'llm_api_url': self.llm_api_url_var.get(),
            'llm_model': self.llm_model_var.get(),
            'chrome_user_data': 'chrome_profile'
        }
        return config
    
    def crawler_failed(self, error_msg):
        """爬虫失败处理"""
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.pause_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.DISABLED)
        self.status_var.set("爬取失败")
        self.log(f"爬虫任务失败: {error_msg}", "ERROR")
            
    def update_progress(self, percent, current):
        """更新进度"""
        self.progress_bar['value'] = percent
        self.status_var.set(f"正在处理第 {current}/{self.total_urls} 个URL")
        self.processed_var.set(f"已处理: {current}")
        self.success_var.set(f"成功: {self.success_count}")
        self.fail_var.set(f"失败: {self.fail_count}")
        
    def crawler_completed(self):
        """爬虫完成"""
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.pause_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.DISABLED)
        self.status_var.set("爬取完成")
        self.log(f"爬虫任务已完成！成功: {self.success_count}, 失败: {self.fail_count}", "SUCCESS")
        
    def pause_crawler(self):
        """暂停/继续爬取"""
        if not self.is_running:
            return
            
        self.is_paused = not self.is_paused
        
        if self.is_paused:
            self.pause_button.config(text="继续")
            self.status_var.set("已暂停")
            self.log("爬虫已暂停", "WARNING")
        else:
            self.pause_button.config(text="暂停")
            self.status_var.set("正在运行")
            self.log("爬虫已继续", "INFO")
            
    def stop_crawler(self):
        """停止爬取"""
        if not self.is_running:
            return
            
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.pause_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.DISABLED)
        self.status_var.set("已停止")
        self.log(f"爬虫已停止。已处理: {self.current_progress}/{self.total_urls}", "WARNING")
        
    def open_output_dir(self):
        """打开输出目录"""
        output_dir = self.output_dir_var.get()
        if os.path.exists(output_dir):
            try:
                os.startfile(output_dir)
            except:
                self.log(f"无法打开目录: {output_dir}", "ERROR")
        else:
            messagebox.showinfo("提示", "输出目录不存在")
            
    def clear_log(self):
        """清空日志"""
        self.log_text.delete(1.0, tk.END)
        self.log("日志已清空", "INFO")
        
    def save_config(self):
        """保存配置到文件"""
        config = {
            'keyword': self.keyword_var.get(),
            'file_path': self.file_path_var.get(),
            'scroll_count': self.scroll_count_var.get(),
            'screenshot_count': self.screenshot_count_var.get(),
            'api_key': self.api_key_var.get(),
            'api_url': self.api_url_var.get(),
            'enable_llm': self.enable_llm_var.get(),
            'headless': self.headless_var.get(),
            'max_urls': self.max_urls_var.get(),
            'batch_size': self.batch_size_var.get()
        }
        
        config_dir = os.path.join("Tickets_for_flypig", "config")
        os.makedirs(config_dir, exist_ok=True)
        
        config_file = os.path.join(config_dir, "settings.json")
        
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            self.log(f"配置已保存到: {config_file}", "SUCCESS")
        except Exception as e:
            self.log(f"保存配置失败: {str(e)}", "ERROR")
            
    def load_config(self):
        """从文件加载配置"""
        config_file = os.path.join("Tickets_for_flypig", "config", "settings.json")
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    
                self.keyword_var.set(config.get('keyword', '镇江'))
                self.file_path_var.set(config.get('file_path', ''))
                self.scroll_count_var.set(config.get('scroll_count', 1))
                self.screenshot_count_var.set(config.get('screenshot_count', 1))
                self.api_key_var.set(config.get('api_key', ''))
                self.api_url_var.set(config.get('api_url', 'https://api.deepseek.com/v1/chat/completions'))
                self.enable_llm_var.set(config.get('enable_llm', True))
                self.headless_var.set(config.get('headless', False))
                self.max_urls_var.set(config.get('max_urls', 1000))
                self.batch_size_var.set(config.get('batch_size', 10))
                
                self.log(f"配置已从 {config_file} 加载", "INFO")
                
                # 更新输出目录
                self.update_output_dir()
                
                # 如果文件路径存在，验证文件
                if self.file_path_var.get() and os.path.exists(self.file_path_var.get()):
                    self.validate_file(self.file_path_var.get())
                
            except Exception as e:
                self.log(f"加载配置失败: {str(e)}", "ERROR")
                
    def on_closing(self):
        """窗口关闭事件"""
        self.save_config()
        self.root.destroy()

def main():
    """主函数"""
    root = tk.Tk()
    app = TicketCrawlerUI(root)
    root.mainloop()
    
if __name__ == "__main__":
    main()
