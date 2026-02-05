# Tkinter UI框架设计文档

## 文件结构
```
Tickets_for_flypig/
├── main_ui.py              # 主UI界面
├── crawler_module.py       # 重构后的爬虫模块
├── config_manager.py       # 配置管理
├── file_validator.py       # 文件验证
├── logger.py              # 日志系统
├── requirements.txt       # 依赖包
├── main.py               # 程序入口
└── README.md             # 使用说明
```

## 主UI界面 (main_ui.py)

### 类结构
```python
class TicketCrawlerUI:
    def __init__(self, root):
        # 初始化变量
        self.is_running = False
        self.is_paused = False
        self.crawler_thread = None
        self.current_progress = 0
        self.total_urls = 0
        
    def create_widgets(self):
        # 创建所有UI组件
        pass
        
    def browse_file(self):
        # 浏览文件
        pass
        
    def validate_file(self, filepath):
        # 验证文件格式和内容
        pass
        
    def update_output_dir(self):
        # 更新输出目录
        pass
        
    def log(self, message, level="INFO"):
        # 添加日志到文本框
        pass
        
    def start_crawler(self):
        # 开始爬取
        pass
        
    def validate_inputs(self):
        # 验证输入
        pass
        
    def run_crawler(self):
        # 运行爬虫（在后台线程中）
        pass
        
    def update_progress(self, percent, current):
        # 更新进度
        pass
        
    def crawler_completed(self):
        # 爬虫完成
        pass
        
    def pause_crawler(self):
        # 暂停/继续爬取
        pass
        
    def stop_crawler(self):
        # 停止爬取
        pass
        
    def open_output_dir(self):
        # 打开输出目录
        pass
        
    def clear_log(self):
        # 清空日志
        pass
        
    def save_config(self):
        # 保存配置到文件
        pass
        
    def load_config(self):
        # 从文件加载配置
        pass
```

### UI布局设计

#### 1. 顶部标题区域
- 软件标题："飞猪门票爬虫软件 (LLM景点分析版)"
- 版本信息：v1.0

#### 2. 左侧配置区域 (LabelFrame: "基本配置")
- **关键词输入**：
  - 标签："关键词:"
  - 输入框：默认值"镇江"，宽度20
- **URL文件选择**：
  - 标签："URL文件:"
  - 输入框：显示文件路径，宽度25
  - 浏览按钮：打开文件选择对话框
- **滚动次数**：
  - 标签："滚动次数:"
  - Spinbox：范围1-10，默认1
- **拍照次数**：
  - 标签："拍照次数:"
  - Spinbox：范围1-10，默认1
- **输出目录**：
  - 标签："输出目录:"
  - 只读输入框：显示自动生成的路径

#### 3. 中间控制区域
- **控制按钮**：
  - 开始爬取按钮（绿色主题）
  - 暂停/继续按钮（黄色主题）
  - 停止按钮（红色主题）
- **功能按钮**：
  - 打开结果文件夹按钮
  - 清空日志按钮
  - 保存配置按钮
- **进度显示**：
  - 进度条：determinate模式
  - 状态标签：显示当前状态
- **统计信息**：
  - URL总数
  - 已处理数量
  - 成功数量

#### 4. 右侧高级设置区域 (LabelFrame: "高级设置")
- **LLM API设置**：
  - API密钥输入框（密码模式）
  - API URL输入框（默认：DeepSeek API）
  - 启用LLM分析复选框
- **浏览器设置**：
  - 无头模式复选框
  - 最大URL数Spinbox（1-10000）
  - 批量大小Spinbox（1-100）

#### 5. 底部日志区域 (LabelFrame: "日志输出")
- ScrolledText文本框：高度15行，可滚动
- 彩色日志：
  - INFO：黑色
  - SUCCESS：绿色
  - WARNING：橙色
  - ERROR：红色

## 关键功能实现

### 1. 多线程处理
```python
# 在后台线程中运行爬虫，防止UI冻结
self.crawler_thread = threading.Thread(target=self.run_crawler, daemon=True)
self.crawler_thread.start()
```

### 2. 线程安全UI更新
```python
# 使用after方法在主线程中更新UI
self.root.after(0, self.update_progress, progress_percent, i+1)
```

### 3. 配置文件管理
- 保存位置：`Tickets_for_flypig/config/settings.json`
- 自动加载上次配置
- 支持手动保存配置

### 4. 文件验证
- 支持.xlsx和.csv格式
- 自动检测URL列
- 验证文件存在性和可读性

### 5. 输出目录管理
- 自动生成：`Tickets_for_flypig/关键词_时间/`
- 创建result子目录
- 支持打开结果文件夹

## 颜色方案
- 主色调：蓝色系
- 按钮颜色：
  - 开始：绿色 (#4CAF50)
  - 暂停：橙色 (#FF9800)
  - 停止：红色 (#F44336)
- 日志颜色：
  - INFO：黑色
  - SUCCESS：绿色
  - WARNING：橙色
  - ERROR：红色

## 响应式设计
- 窗口大小：1200x800
- 组件使用grid布局，支持拉伸
- 日志区域可随窗口大小调整

## 错误处理
1. 输入验证失败时显示错误对话框
2. 文件操作失败时记录错误日志
3. 爬虫异常时安全停止并恢复UI状态
4. 配置加载失败时使用默认值

## 下一步实现
1. 创建重构后的爬虫模块
2. 实现UI与爬虫的集成
3. 添加完整的配置管理
4. 实现文件验证逻辑
5. 测试UI功能
6. 打包为exe文件