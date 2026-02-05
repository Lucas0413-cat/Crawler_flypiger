# UI与爬虫逻辑集成设计

## 集成架构

### 整体架构图
```mermaid
graph TB
    A[UI主线程] --> B[控制线程]
    B --> C[爬虫工作线程]
    C --> D[浏览器驱动]
    C --> E[文件系统]
    C --> F[LLM API]
    
    D --> G[网页交互]
    E --> H[结果保存]
    F --> I[景点分析]
    
    C --> J[回调接口]
    J --> K[UI更新]
    
    style A fill:#e1f5fe
    style C fill:#f3e5f5
    style J fill:#e8f5e8
```

## 线程管理

### 主线程 (UI线程)
- 负责UI渲染和用户交互
- 不能执行耗时操作
- 通过`after()`方法调度UI更新

### 爬虫工作线程
- 执行实际的爬虫任务
- 通过回调与UI线程通信
- 支持暂停、继续、停止控制

### 通信机制
```python
# UI线程 -> 工作线程：通过共享变量
self.is_running = True/False
self.is_paused = True/False
self.should_stop = True/False

# 工作线程 -> UI线程：通过回调函数
self.progress_callback(current, total, percent, status)
self.log_callback(message, level)
self.status_callback(status, data)
```

## 回调接口设计

### 进度回调
```python
def progress_callback(current, total, percent, status):
    """
    进度更新回调
    
    参数:
    - current: 当前处理的URL序号
    - total: 总URL数量
    - percent: 完成百分比
    - status: 状态描述
    """
    # 在主线程中更新UI
    root.after(0, update_progress_ui, current, total, percent, status)
```

### 日志回调
```python
def log_callback(message, level="INFO"):
    """
    日志回调
    
    参数:
    - message: 日志消息
    - level: 日志级别 (INFO, SUCCESS, WARNING, ERROR)
    """
    # 在主线程中添加日志到文本框
    root.after(0, add_log_to_ui, message, level)
```

### 状态回调
```python
def status_callback(status, data=None):
    """
    状态更新回调
    
    参数:
    - status: 状态类型 (started, paused, resumed, stopped, completed, error)
    - data: 附加数据
    """
    # 在主线程中更新状态
    root.after(0, update_status_ui, status, data)
```

## 集成流程

### 1. 启动流程
```
用户点击"开始爬取"按钮
    ↓
验证输入参数
    ↓
创建爬虫配置对象
    ↓
设置回调函数
    ↓
启动爬虫工作线程
    ↓
更新UI状态为"运行中"
    ↓
开始处理URL
```

### 2. URL处理流程
```
从工作线程获取URL列表
    ↓
对于每个URL:
    ↓
检查暂停/停止标志
    ↓
调用进度回调(开始处理)
    ↓
打开浏览器访问URL
    ↓
检测和处理验证码
    ↓
查找票种按钮并点击
    ↓
截图保存
    ↓
提取价格信息
    ↓
调用LLM分析景点
    ↓
保存结果到文件
    ↓
调用进度回调(处理完成)
    ↓
延迟等待
```

### 3. 暂停/继续流程
```
用户点击"暂停"按钮
    ↓
设置 is_paused = True
    ↓
工作线程检测到暂停标志
    ↓
进入等待循环
    ↓
调用状态回调("paused")
    ↓
UI更新为暂停状态
    
用户点击"继续"按钮
    ↓
设置 is_paused = False
    ↓
工作线程退出等待循环
    ↓
调用状态回调("resumed")
    ↓
继续处理下一个URL
```

### 4. 停止流程
```
用户点击"停止"按钮
    ↓
设置 should_stop = True
    ↓
工作线程检测到停止标志
    ↓
安全关闭浏览器驱动
    ↓
保存当前进度
    ↓
清理资源
    ↓
调用状态回调("stopped")
    ↓
UI恢复为初始状态
```

## 数据流设计

### 配置数据流
```python
# UI -> 配置对象
config = CrawlerConfig()
config.keyword = ui.keyword_var.get()
config.input_file = ui.file_path_var.get()
config.scroll_count = ui.scroll_count_var.get()
config.screenshot_count = ui.screenshot_count_var.get()
config.enable_llm = ui.enable_llm_var.get()
config.llm_api_key = ui.api_key_var.get()
# ... 其他配置

# 配置对象 -> 爬虫
crawler = TicketCrawler(config)
```

### 进度数据流
```python
# 爬虫 -> UI
def on_progress(current, total, percent, status):
    ui.progress_bar['value'] = percent
    ui.status_var.set(f"正在处理第 {current}/{total} 个URL: {status}")
    ui.processed_var.set(f"已处理: {current}")
```

### 结果数据流
```python
# 爬虫 -> 文件系统
# 每个URL的结果保存到独立文件夹
# 总体结果保存到Excel文件
# 日志保存到文本文件

# 文件系统 -> UI
# UI可以打开结果文件夹查看文件
```

## 错误处理集成

### UI错误处理
```python
try:
    # 启动爬虫
    crawler.start()
except ValidationError as e:
    # 显示错误对话框
    messagebox.showerror("输入错误", str(e))
except FileNotFoundError as e:
    # 显示文件错误
    messagebox.showerror("文件错误", str(e))
except Exception as e:
    # 显示未知错误
    messagebox.showerror("系统错误", f"未知错误: {str(e)}")
```

### 爬虫错误处理
```python
def process_url(url):
    try:
        # URL处理逻辑
        result = do_crawling(url)
        return result
    except CaptchaError as e:
        # 验证码错误，记录并跳过
        log_callback(f"验证码错误: {str(e)}", "WARNING")
        return None
    except TimeoutError as e:
        # 超时错误，重试或跳过
        log_callback(f"超时错误: {str(e)}", "WARNING")
        return None
    except Exception as e:
        # 其他错误，记录并继续
        log_callback(f"处理URL失败: {str(e)}", "ERROR")
        return None
```

## 资源管理

### 浏览器资源
```python
class BrowserManager:
    def __init__(self):
        self.driver = None
        
    def start(self):
        # 启动浏览器
        if not self.driver:
            self.driver = webdriver.Chrome(...)
            
    def stop(self):
        # 停止浏览器
        if self.driver:
            self.driver.quit()
            self.driver = None
            
    def restart(self):
        # 重启浏览器（处理崩溃）
        self.stop()
        time.sleep(2)
        self.start()
```

### 文件资源
```python
class FileManager:
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.current_files = set()
        
    def create_url_folder(self, url_index, title):
        # 创建URL文件夹
        folder_name = f"{url_index:03d}_{sanitize_filename(title)}"
        folder_path = os.path.join(self.output_dir, "result", folder_name)
        os.makedirs(folder_path, exist_ok=True)
        return folder_path
        
    def save_result(self, folder_path, data):
        # 保存结果文件
        with open(os.path.join(folder_path, "result.json"), 'w') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
```

## 性能优化

### 内存优化
1. 及时释放不再使用的资源
2. 使用生成器处理大量URL
3. 分批保存结果，避免内存溢出

### 速度优化
1. 合理设置请求延迟
2. 使用连接池（如果适用）
3. 并行处理（可选功能）

### UI响应优化
1. 使用`after()`方法避免UI冻结
2. 批量更新UI，减少回调频率
3. 使用进度条而不是详细日志

## 测试策略

### 单元测试
1. 测试各个回调函数
2. 测试配置对象
3. 测试文件验证

### 集成测试
1. 测试UI与爬虫的完整流程
2. 测试暂停/继续功能
3. 测试错误恢复

### 性能测试
1. 测试大量URL的处理
2. 测试内存使用情况
3. 测试UI响应速度

## 部署考虑

### 依赖管理
```txt
# requirements.txt
selenium>=4.15.0
pandas>=2.0.0
openpyxl>=3.1.0
Pillow>=10.0.0
pytesseract>=0.3.10
requests>=2.31.0
webdriver-manager>=4.0.0
```

### 环境要求
1. Python 3.8+
2. Chrome浏览器
3. Tesseract OCR（可选）
4. 网络连接

### 打包考虑
1. 包含必要的驱动文件
2. 处理相对路径
3. 配置文件的默认位置