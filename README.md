# 飞猪门票爬虫软件 (FlyPiger Ticket Crawler)

一个基于Python的图形用户界面爬虫软件，用于爬取飞猪门票信息并进行LLM景点分析。

## 项目概述

本项目是一个完整的爬虫解决方案，包含：
- **图形用户界面**：使用Tkinter开发的简单实用界面
- **完整爬虫功能**：LLM景点分析、价格提取、截图保存等
- **配置管理**：自动保存用户设置和API密钥
- **进度跟踪**：实时显示爬取进度和统计信息
- **打包发布**：可使用PyInstaller打包为单个exe文件

## 版本信息

当前版本：**1.0.0**  
发布日期：2026-02-05

## 项目结构

```
Crawler_flypiger/
├── Tickets_for_flypig/          # 主程序目录
│   ├── main.py                 # 程序入口点
│   ├── main_ui.py              # 主UI界面
│   ├── config_manager.py       # 配置管理模块
│   ├── utils.py                # 工具函数模块
│   ├── crawler/core.py         # 爬虫核心模块
│   ├── test_basic.py           # 基本功能测试
│   ├── pyinstaller_build.py    # 打包脚本
│   ├── README.md               # 详细使用说明
│   └── assets/                 # 资源文件
├── plans/                      # 项目计划和设计文档
└── README.md                   # 本项目说明文档
```

## 快速开始

### 使用打包版本（推荐）

1. 下载最新发布的 `飞猪门票爬虫软件.exe`
2. 双击运行即可使用

### 从源代码运行

1. 确保已安装Python 3.7+
2. 安装依赖包：
   ```bash
   pip install selenium pandas openpyxl Pillow requests webdriver-manager
   ```
3. 运行主程序：
   ```bash
   cd Tickets_for_flypig
   python main.py
   ```

## 功能特点

1. **图形用户界面**：直观的Tkinter界面，易于操作
2. **完整爬虫功能**：保留原爬虫的所有功能
3. **文件支持**：支持Excel (.xlsx) 和 CSV (.csv) 格式的URL文件
4. **配置管理**：自动保存用户设置和API密钥
5. **进度跟踪**：实时显示爬取进度和统计信息
6. **日志系统**：详细的日志输出，支持不同级别的日志信息
7. **打包发布**：可使用PyInstaller打包为单个exe文件

## 使用说明

详细的使用说明请参考 [Tickets_for_flypig/README.md](Tickets_for_flypig/README.md)

## 开发计划

项目开发计划和设计文档位于 `plans/` 目录，包括：
- UI设计说明
- 爬虫代码重构计划
- 配置文件管理设计
- 打包为exe文件计划
- 完整项目计划总结

## 许可证

本项目基于原有爬虫代码开发，保留所有原功能。

## 联系方式

如有问题，请参考原始代码或联系开发者。

## GitHub仓库

项目地址：https://github.com/Lucas0413-cat/Crawler_flypiger.git