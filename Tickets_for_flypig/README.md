# 飞猪门票爬虫软件 (LLM景点分析版)

基于"江苏—镇江（OK）/镇江门票爬虫_LLM景点分析版.py"模板开发的图形用户界面爬虫软件。

## 功能特点

1. **图形用户界面**：使用Tkinter开发的简单实用界面
2. **完整爬虫功能**：保留原爬虫的所有功能（LLM景点分析、价格提取、截图保存等）
3. **文件支持**：支持Excel (.xlsx) 和 CSV (.csv) 格式的URL文件
4. **配置管理**：自动保存用户设置和API密钥
5. **进度跟踪**：实时显示爬取进度和统计信息
6. **日志系统**：详细的日志输出，支持不同级别的日志信息
7. **打包发布**：可使用PyInstaller打包为单个exe文件

## 系统要求

- Windows 7/10/11
- Python 3.7+ (仅开发环境需要)
- Chrome浏览器 (用于Selenium爬取)

## 快速开始

### 方法1：使用打包的exe文件（推荐）

1. 进入 `Tickets_for_flypig/dist/` 目录
2. 双击运行 `飞猪门票爬虫软件.exe`
3. 程序将自动启动图形界面

### 方法2：从源代码运行

1. 确保已安装Python 3.7+
2. 安装依赖包：
   ```
   pip install selenium pandas openpyxl Pillow requests webdriver-manager
   ```
3. 进入 `Tickets_for_flypig/` 目录
4. 运行主程序：
   ```
   python main.py
   ```

## 使用说明

### 1. 准备URL文件
- 文件格式：Excel (.xlsx) 或 CSV (.csv)
- 必须包含至少两列：`地点名称` 和 `URL`
- 示例文件格式：
  ```
  地点名称,URL
  北固山公园,https://detail.youzan.com/show/goods?alias=...
  金山公园,https://detail.youzan.com/show/goods?alias=...
  ```

### 2. 运行爬虫
1. 在UI中输入关键词（如"镇江"）
2. 点击"浏览"按钮选择URL文件
3. 设置滚动次数和拍照次数
4. 点击"开始爬取"按钮
5. 查看进度条和日志输出

### 3. 查看结果
- 结果保存在 `Tickets_for_flypig/关键词_时间/` 目录下
- 子目录 `result/` 包含详细的爬取结果
- 每个URL的截图和分析结果保存在单独的文件夹中

## 高级设置

### LLM API设置
- 启用/禁用LLM景点分析功能
- 配置API密钥和API URL
- 支持DeepSeek等LLM API

### 浏览器设置
- 无头模式：不显示浏览器窗口
- 最大URL数：限制爬取的URL数量
- 批量大小：控制批量处理的URL数量

## 故障排除

### 常见问题

1. **程序启动失败**
   - 检查是否安装了所有依赖包
   - 确保Chrome浏览器已安装
   - 查看错误日志：`%USERPROFILE%/ticket_crawler_error.log`

2. **文件验证失败**
   - 确保文件格式正确（Excel或CSV）
   - 检查文件是否包含`地点名称`和`URL`列
   - 确保文件没有被其他程序占用

3. **爬虫运行缓慢**
   - 减少滚动次数和拍照次数
   - 启用无头模式
   - 减少最大URL数

### 错误日志
- 程序错误保存到：`%USERPROFILE%/ticket_crawler_error.log`
- UI日志显示在程序界面的日志区域

## 项目结构

```
Tickets_for_flypig/
├── main.py              # 程序入口点
├── main_ui.py           # 主UI界面
├── config_manager.py    # 配置管理模块
├── utils.py             # 工具函数模块
├── crawler/
│   └── core.py         # 爬虫核心模块
├── test_basic.py       # 基本功能测试
├── pyinstaller_build.py # 打包脚本
├── dist/               # 打包输出目录
│   └── 飞猪门票爬虫软件.exe
└── README.md           # 本文档
```

## 开发说明

### 重新打包exe文件
```
cd Tickets_for_flypig
python pyinstaller_build.py
```

### 运行测试
```
cd Tickets_for_flypig
python test_basic.py
```

## 许可证

本项目基于原有爬虫代码开发，保留所有原功能。

## 联系方式

如有问题，请参考原始代码或联系开发者。
