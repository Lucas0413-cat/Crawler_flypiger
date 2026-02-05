# 打包为exe文件计划

## 打包目标
将Python爬虫软件打包为独立的Windows可执行文件(.exe)，方便用户在没有Python环境的电脑上使用。

## 打包工具选择

### 备选方案比较
| 工具 | 优点 | 缺点 | 选择理由 |
|------|------|------|----------|
| **PyInstaller** | 1. 支持单文件打包<br>2. 跨平台支持<br>3. 社区活跃<br>4. 配置灵活 | 1. 打包文件较大<br>2. 启动速度稍慢 | **推荐**：功能全面，文档丰富 |
| **cx_Freeze** | 1. 打包文件较小<br>2. 启动速度快 | 1. 配置复杂<br>2. 社区较小 | 备选方案 |
| **Nuitka** | 1. 编译为C，性能好<br>2. 文件小 | 1. 编译时间长<br>2. 兼容性问题多 | 性能要求高时考虑 |
| **Py2exe** | 1. 简单易用 | 1. 只支持Windows<br>2. 更新慢 | 已过时，不推荐 |

**最终选择：PyInstaller** - 最适合桌面应用打包，支持单文件分发。

## 打包配置

### 基本配置 (pyinstaller_config.py)
```python
# pyinstaller_config.py
import os
import sys
from PyInstaller.__main__ import run

# 项目配置
PROJECT_NAME = "飞猪门票爬虫"
VERSION = "1.0.0"
AUTHOR = "Your Name"
DESCRIPTION = "飞猪门票爬虫软件 (LLM景点分析版)"

# 路径配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "Tickets_for_flypig")
DIST_DIR = os.path.join(BASE_DIR, "dist")
BUILD_DIR = os.path.join(BASE_DIR, "build")

# 主程序入口
MAIN_SCRIPT = os.path.join(SRC_DIR, "main.py")
ICON_FILE = os.path.join(SRC_DIR, "assets", "icon.ico") if os.path.exists(os.path.join(SRC_DIR, "assets", "icon.ico")) else None

# PyInstaller配置
pyinstaller_args = [
    MAIN_SCRIPT,
    '--name', f'{PROJECT_NAME}_v{VERSION}',
    '--onefile',  # 打包为单个exe文件
    '--windowed',  # 不显示控制台窗口
    '--clean',     # 清理临时文件
    '--noconfirm', # 覆盖输出目录时不确认
    '--distpath', DIST_DIR,
    '--workpath', BUILD_DIR,
    '--specpath', BASE_DIR,
]

# 添加图标
if ICON_FILE and os.path.exists(ICON_FILE):
    pyinstaller_args.extend(['--icon', ICON_FILE])

# 添加数据文件
pyinstaller_args.extend([
    '--add-data', f'{os.path.join(SRC_DIR, "config")};config',
    '--add-data', f'{os.path.join(SRC_DIR, "assets")};assets',
])

# 隐藏导入
pyinstaller_args.extend([
    '--hidden-import', 'pandas',
    '--hidden-import', 'openpyxl',
    '--hidden-import', 'selenium',
    '--hidden-import', 'webdriver_manager',
    '--hidden-import', 'PIL',
    '--hidden-import', 'pytesseract',
    '--hidden-import', 'requests',
    '--hidden-import', 'tkinter',
    '--hidden-import', 'queue',
    '--hidden-import', 'threading',
    '--hidden-import', 'json',
    '--hidden-import', 'os',
    '--hidden-import', 'sys',
    '--hidden-import', 'time',
    '--hidden-import', 'datetime',
    '--hidden-import', 're',
    '--hidden-import', 'base64',
    '--hidden-import', 'random',
    '--hidden-import', 'io',
])

# 排除不必要的模块（减小体积）
pyinstaller_args.extend([
    '--exclude-module', 'matplotlib',
    '--exclude-module', 'numpy',
    '--exclude-module', 'scipy',
    '--exclude-module', 'sklearn',
    '--exclude-module', 'torch',
    '--exclude-module', 'tensorflow',
])

# UPX压缩（可选，减小文件体积）
UPX_DIR = os.path.join(BASE_DIR, "upx")
if os.path.exists(UPX_DIR):
    pyinstaller_args.extend(['--upx-dir', UPX_DIR])

if __name__ == '__main__':
    print(f"开始打包 {PROJECT_NAME} v{VERSION}...")
    print(f"源目录: {SRC_DIR}")
    print(f"输出目录: {DIST_DIR}")
    print(f"参数: {' '.join(pyinstaller_args)}")
    
    sys.argv = [sys.argv[0]] + pyinstaller_args
    run()
```

### 依赖文件清单
```txt
# requirements.txt
# 核心依赖
selenium==4.15.0
pandas==2.0.0
openpyxl==3.1.0
Pillow==10.0.0
requests==2.31.0
webdriver-manager==4.0.0

# OCR支持（可选）
pytesseract==0.3.10

# 打包工具
pyinstaller==5.13.0

# 开发工具
black==23.0.0
flake8==6.0.0
pytest==7.4.0
```

## 打包步骤

### 步骤1：环境准备
```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装PyInstaller
pip install pyinstaller
```

### 步骤2：项目结构调整
```
Tickets_for_flypig/
├── main.py              # 程序入口点
├── main_ui.py           # 主UI界面
├── crawler/             # 爬虫模块
│   ├── __init__.py
│   ├── core.py
│   ├── config.py
│   └── ...
├── utils/               # 工具模块
│   ├── __init__.py
│   ├── logger.py
│   └── ...
├── assets/              # 资源文件
│   ├── icon.ico
│   └── logo.png
├── config/              # 配置文件
│   └── default_settings.json
└── data/                # 示例数据
    └── sample_urls.xlsx
```

### 步骤3：创建程序入口点
```python
# main.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞猪门票爬虫软件 - 主程序入口
"""

import os
import sys
import traceback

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
        
        # 导入主UI
        from main_ui import main as ui_main
        
        # 运行UI
        ui_main()
        
    except Exception as e:
        # 记录错误到文件
        error_file = os.path.join(os.path.expanduser('~'), 'ticket_crawler_error.log')
        with open(error_file, 'w', encoding='utf-8') as f:
            f.write(f"程序启动失败:\n")
            f.write(f"错误类型: {type(e).__name__}\n")
            f.write(f"错误信息: {str(e)}\n")
            f.write(f"堆栈跟踪:\n")
            traceback.print_exc(file=f)
            
        print(f"程序启动失败，错误已保存到: {error_file}")
        input("按回车键退出...")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### 步骤4：处理特殊依赖

#### Chrome驱动处理
```python
# browser_manager.py
def get_chrome_driver():
    """获取Chrome驱动（兼容打包环境）"""
    if getattr(sys, 'frozen', False):
        # 打包环境：使用webdriver-manager自动下载
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
        
        driver_path = ChromeDriverManager().install()
        service = Service(driver_path)
        return webdriver.Chrome(service=service, options=chrome_options)
    else:
        # 开发环境：使用本地驱动
        return webdriver.Chrome(options=chrome_options)
```

#### 资源文件处理
```python
# resource_manager.py
import sys
import os

def get_resource_path(relative_path):
    """获取资源文件的绝对路径（兼容打包环境）"""
    if getattr(sys, 'frozen', False):
        # 打包环境
        base_path = sys._MEIPASS
    else:
        # 开发环境
        base_path = os.path.dirname(os.path.abspath(__file__))
        
    return os.path.join(base_path, relative_path)

# 使用示例
icon_path = get_resource_path("assets/icon.ico")
config_path = get_resource_path("config/default_settings.json")
```

### 步骤5：执行打包命令
```bash
# 方法1：使用配置脚本
python pyinstaller_config.py

# 方法2：直接使用PyInstaller命令
pyinstaller --onefile --windowed --name "飞猪门票爬虫" ^
  --add-data "Tickets_for_flypig/config;config" ^
  --add-data "Tickets_for_flypig/assets;assets" ^
  --hidden-import pandas --hidden-import selenium ^
  --icon Tickets_for_flypig/assets/icon.ico ^
  Tickets_for_flypig/main.py
```

### 步骤6：测试打包结果
```bash
# 1. 检查生成的文件
ls -la dist/

# 2. 运行测试
dist/飞猪门票爬虫.exe

# 3. 在不同环境测试
# - Windows 10
# - Windows 11
# - 无Python环境的电脑
```

## 打包优化

### 减小文件体积
```python
# pyinstaller_optimize.py
optimization_args = [
    '--strip',          # 去除调试信息
    '--noupx',          # 不使用UPX压缩（如果UPX导致问题）
    '--optimize', '2',  # 优化级别
]

# 排除不必要的包
exclude_packages = [
    'test', 'tests', 'unittest', 'pytest',
    'setuptools', 'pip', 'wheel',
    'numpy', 'scipy', 'matplotlib',
]
```

### 版本信息配置
```python
# version_info.py
version_info = {
    'version': '1.0.0',
    'company_name': 'Your Company',
    'file_description': '飞猪门票爬虫软件',
    'internal_name': 'TicketCrawler',
    'legal_copyright': '© 2025 Your Company. All rights reserved.',
    'original_filename': '飞猪门票爬虫.exe',
    'product_name': '飞猪门票爬虫软件',
}

# 创建版本资源文件
version_content = f"""
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={tuple(map(int, version_info['version'].split('.')))},
    prodvers={tuple(map(int, version_info['version'].split('.')))},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        u'040904B0',
        [
          StringStruct(u'CompanyName', u'{version_info["company_name"]}'),
          StringStruct(u'FileDescription', u'{version_info["file_description"]}'),
          StringStruct(u'FileVersion', u'{version_info["version"]}'),
          StringStruct(u'InternalName', u'{version_info["internal_name"]}'),
          StringStruct(u'LegalCopyright', u'{version_info["legal_copyright"]}'),
          StringStruct(u'OriginalFilename', u'{version_info["original_filename"]}'),
          StringStruct(u'ProductName', u'{version_info["product_name"]}'),
          StringStruct(u'ProductVersion', u'{version_info["version"]}'),
        ])
    ]),
    VarFileInfo([VarStruct(u'Translation', [0x409, 1200])])
  ]
)
"""
```

## 安装程序制作

### 使用Inno Setup创建安装程序
```iss
; setup.iss
[Setup]
AppName=飞猪门票爬虫软件
AppVersion=1.0.0
AppPublisher=Your Company
AppPublisherURL=https://example.com
AppSupportURL=https://example.com/support
AppUpdatesURL=https://example.com/updates
DefaultDirName={pf}\飞猪门票爬虫
DefaultGroupName=飞猪门票爬虫
Compression=lzma2
SolidCompression=yes
OutputDir=installer
OutputBaseFilename=飞猪门票爬虫_安装程序
SetupIconFile=assets\icon.ico
LicenseFile=LICENSE.txt
UninstallDisplayIcon={app}\飞猪门票爬虫.exe

[Files]
Source: "dist\飞猪门票爬虫.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\*"; DestDir: "{app}\assets"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "config\*"; DestDir: "{app}\config"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "README.txt"; DestDir: "{app}"; Flags: isreadme

[Icons]
Name: "{group}\飞猪门票爬虫"; Filename: "{app}\飞猪门票爬虫.exe"
Name: "{group}\卸载飞猪门票爬虫"; Filename: "{uninstallexe}"
Name: "{commondesktop}\飞猪门票爬虫"; Filename: "{app}\飞猪门票爬虫.exe"

[Run]
Filename: "{app}\飞猪门票爬虫.exe"; Description: "启动飞猪门票爬虫"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\TicketCrawler"
```

### 创建便携版（Portable）
```python
# portable_version.py
"""
便携版配置：将所有文件放在同一目录，不写注册表
"""
import os
import shutil

def create_portable_version():
    """创建便携版"""
    portable_dir = "飞猪门票爬虫_便携版"
    
    # 创建目录结构
    os.makedirs(portable_dir, exist_ok=True)
    os.makedirs(os.path.join(portable_dir, "config"), exist_ok=True)
    os.makedirs(os.path.join(portable_dir, "data"), exist_ok=True)
    os.makedirs(os.path.join(portable_dir, "logs"), exist_ok=True)
    
    # 复制文件
    shutil.copy("dist/飞猪门票爬虫.exe", portable_dir)
    shutil.copy("README.txt", portable_dir)
    shutil.copytree("assets", os.path.join(portable_dir, "assets"), dirs_exist_ok=True)
    
    # 创建便携版配置文件
    portable_config = {
        "portable": True,
        "data_dir": "./data",
        "config_dir": "./config",
        "log_dir": "./logs"
    }
    
    import json
    with open(os.path.join(portable_dir, "portable_config.json"), "w") as f:
        json.dump(portable_config, f, indent=2)
        
    print(f"便携版已创建到: {portable_dir}")
```

## 测试打包结果

### 功能测试清单
```markdown
## 打包后功能测试清单

### 基本功能
- [ ] exe文件可以正常启动
- [ ] 主窗口正常显示
- [ ] 所有UI组件正常

### 文件操作
- [ ] 文件浏览对话框正常工作
- [ ] 可以读取Excel/CSV文件
- [ ] 可以保存结果文件

### 爬虫功能
- [ ] 可以启动爬虫
- [ ] 可以暂停/继续/停止
- [ ] 浏览器可以正常打开
- [ ] 截图功能正常

### 配置管理
- [ ] 配置文件可以保存
- [ ] 配置文件可以加载
- [ ] 配置目录正确创建

### 错误处理
- [ ] 缺少依赖时友好提示
- [ ] 网络错误时正确处理
- [ ] 崩溃时生成错误日志

### 性能测试
- [ ] 启动时间 < 5秒
- [ ] 内存使用 < 500MB
- [ ] 处理速度可接受
```

### 兼容性测试
```bash
# 在不同Windows版本测试
1. Windows 10 专业版
2. Windows 11 家庭版
3. Windows Server 2019

# 在不同环境测试
1. 有Python环境的电脑
2. 无Python环境的电脑
3. 有/无管理员权限
4. 有/无网络连接
```

## 常见问题解决

### 问题1：打包后文件太大
**解决方案**：
1. 使用UPX压缩
2. 排除不必要的包
3. 使用虚拟环境避免全局包

### 问题2：打包后无法启动
**解决方案**：
1. 检查控制台错误：`exe文件 --debug`
2. 添加更多hidden-import
3. 检查资源文件路径

### 问题3：浏览器驱动问题
**解决方案**：
1. 使用webdriver-manager自动管理
2. 打包时包含驱动或自动下载
3. 提供手动安装选项

### 问题4：防病毒软件误报
**解决方案**：
1. 代码签名（如果有证书）
2. 提交到杀毒软件白名单
3. 提供MD5/SHA256校验码

## 发布准备

### 发布文件清单
```
发布包_v1.0.0/
├── 飞猪门票爬虫.exe          # 主程序
├── 飞猪门票爬虫_安装程序.exe   # 安装程序
├── 飞猪门票爬虫_便携版.zip    # 便携版压缩包
├── README.txt               # 说明文档
├── CHANGELOG.txt           # 更新日志
├── LICENSE.txt             # 许可证
└── checksums.txt          # 文件校验码
```

### 版本管理
```python
# version.py
__version__ = "1.0.0"
__build_date__ = "2025-02-05"
__changelog__ = """
v1.0.0 (2025-02-05)
- 初始版本发布
- 支持Excel/CSV文件导入
- 支持LLM景点分析
- 支持进度保存和恢复
"""
```

## 自动化打包脚本

```python
# build_release.py
"""
自动化打包和发布脚本
"""
import os
import sys
import shutil
import subprocess
import hashlib
from datetime import datetime

class ReleaseBuilder:
    def __init__(self, version="1.0.0"):
        self.version = version
        self.build_date = datetime.now().strftime("%Y%m%d")
        
    def clean_build(self):
        """清理构建目录"""
        dirs_to_clean = ["dist", "build", "__pycache__"]
        for dir_name in dirs_to_clean:
            if os.path.exists(dir_name):
                shutil.rmtree(dir_name)
                
    def run_tests(self):
        """运行测试"""
        print("运行测试...")
        result = subprocess.run([sys.executable, "-m", "pytest", "tests/"], 
                               capture_output=True, text=True)
        if result.returncode != 0:
            print("测试失败!")
            print(result.stdout)
            print(result.stderr)
            return False
        print("测试通过!")
        return True
        
    def build_exe(self):
        """构建exe文件"""
        print("构建exe文件...")
        result = subprocess.run([sys.executable, "pyinstaller_config.py"], 
                               capture_output=True, text=True)
        if result.returncode != 0:
            print("构建失败!")
            print(result.stdout)
            print(result.stderr)
            return False
        print("exe构建成功!")
        return True
        
    def create_checksums(self, filepath):
        """创建文件校验码"""
        algorithms = ['md5', 'sha1', 'sha256']
        checksums = {}
        
        with open(filepath, 'rb') as f:
            data = f.read()
            
        for algo in algorithms:
            hash_func = getattr(hashlib, algo)()
            hash_func.update(data)
            checksums[algo] = hash_func.hexdigest()
            
        return checksums
        
    def build_release(self):
        """构建发布包"""
        print(f"开始构建版本 {self.version}...")
        
        # 1. 清理
        self.clean_build()
        
        # 2. 测试
        if not self.run_tests():
            return False
            
        # 3. 构建
        if not self.build_exe():
            return False
            
        # 4. 创建发布目录
        release_dir = f"release_v{self.version}_{self.build_date}"
        os.makedirs(release_dir, exist_ok=True)
        
        # 5. 复制文件
        exe_source = f"dist/飞猪门票爬虫_v{self.version}.exe"
        exe_dest = os.path.join(release_dir, "飞猪门票爬虫.exe")
        shutil.copy(exe_source, exe_dest)
        
        # 6. 创建校验码
        checksums = self.create_checksums(exe_dest)
        with open(os.path.join(release_dir, "checksums.txt"), "w") as f:
            f.write(f"文件: 飞猪门票爬虫.exe\n")
            f.write(f"版本: {self.version}\n")
            f.write(f"构建日期: {self.build_date}\n\n")
            for algo, value in checksums.items():
                f.write(f"{algo.upper()}: {value}\n")
                
        # 7. 复制文档
        docs = ["README.txt", "CHANGELOG.txt", "LICENSE.txt"]
        for doc in docs:
            if os.path.exists(doc):
                shutil.copy(doc, release_dir)
                
        print(f"发布包已创建到: {release_dir}")
        return True
        
if __name__ == "__main__":
    builder = ReleaseBuilder(version="1.0.0")
    builder.build_release()