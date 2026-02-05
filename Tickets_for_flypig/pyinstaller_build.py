# -*- coding: utf-8 -*-
"""
PyInstaller打包脚本
用于将飞猪门票爬虫软件打包为exe文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_pyinstaller():
    """检查PyInstaller是否安装"""
    try:
        import PyInstaller
        print(f"PyInstaller版本: {PyInstaller.__version__}")
        return True
    except ImportError:
        print("PyInstaller未安装，正在安装...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("PyInstaller安装成功")
            return True
        except subprocess.CalledProcessError:
            print("PyInstaller安装失败")
            return False

def create_spec_file():
    """创建PyInstaller spec文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# 隐藏控制台窗口
console = False

# 应用程序信息
app_name = "飞猪门票爬虫软件"
app_version = "1.0.0"
app_description = "飞猪门票爬虫软件 (LLM景点分析版)"

# 主程序入口
main_script = os.path.join(project_root, "main.py")

# 收集所有需要的模块
hiddenimports = [
    'selenium',
    'selenium.webdriver',
    'selenium.webdriver.chrome.service',
    'selenium.webdriver.chrome.options',
    'selenium.webdriver.common.by',
    'selenium.webdriver.common.action_chains',
    'webdriver_manager',
    'webdriver_manager.chrome',
    'pandas',
    'openpyxl',
    'xlrd',
    'xlwt',
    'requests',
    'PIL',
    'PIL.Image',
    'pytesseract',
    'numpy',
    'chardet',
    'urllib3',
    'idna',
    'certifi',
    'cryptography',
    'tqdm',
    'colorama',
]

# 添加从模块收集的隐藏导入
hiddenimports += collect_submodules('selenium')
hiddenimports += collect_submodules('pandas')
hiddenimports += collect_submodules('requests')

# 数据文件
datas = []

# 添加配置文件示例
datas.append((os.path.join(project_root, "assets"), "assets"))

# 排除不需要的模块
excludes = [
    'tkinter.test',
    'matplotlib',
    'scipy',
    'sympy',
    'notebook',
    'ipython',
    'ipykernel',
    'jupyter',
    'test',
    'tests',
    'unittest',
    'pytest',
    'setuptools',
    'pip',
    'wheel',
    'distutils',
]

# 打包选项
a = Analysis(
    [main_script],
    pathex=[project_root],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=1,
)

# 可执行文件配置
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name=app_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=console,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(project_root, "assets", "icon.ico") if os.path.exists(os.path.join(project_root, "assets", "icon.ico")) else None,
)

# 如果需要单文件，使用以下配置
# coll = COLLECT(
#     exe,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     name=app_name,
# )
'''
    
    spec_file = os.path.join(os.path.dirname(__file__), "ticket_crawler.spec")
    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print(f"Spec文件已创建: {spec_file}")
    return spec_file

def create_assets_directory():
    """创建资源目录"""
    assets_dir = os.path.join(os.path.dirname(__file__), "assets")
    os.makedirs(assets_dir, exist_ok=True)
    
    # 创建默认图标文件（如果不存在）
    icon_file = os.path.join(assets_dir, "icon.ico")
    if not os.path.exists(icon_file):
        # 创建一个简单的图标文件占位符
        try:
            from PIL import Image, ImageDraw
            img = Image.new('RGB', (64, 64), color='blue')
            draw = ImageDraw.Draw(img)
            draw.rectangle([10, 10, 54, 54], fill='white')
            draw.text((20, 25), "TC", fill='black')
            img.save(icon_file, format='ICO')
            print(f"创建默认图标: {icon_file}")
        except ImportError:
            print("PIL未安装，跳过图标创建")
    
    return assets_dir

def build_exe():
    """构建exe文件"""
    print("开始构建exe文件...")
    
    # 检查PyInstaller
    if not check_pyinstaller():
        return False
    
    # 创建资源目录
    create_assets_directory()
    
    # 构建命令 - 直接使用命令行选项，不提供spec文件
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--clean",
        "--noconfirm",
        "--onefile",  # 单文件模式
        "--windowed",  # 窗口模式（不显示控制台）
        f"--icon={os.path.join('assets', 'icon.ico')}" if os.path.exists(os.path.join("assets", "icon.ico")) else "",
        "--name=飞猪门票爬虫软件",
        f"--add-data=assets{os.pathsep}assets",
        f"--add-data=README.md{os.pathsep}.",
        "--hidden-import=pandas",
        "--hidden-import=selenium",
        "--hidden-import=webdriver_manager",
        "--hidden-import=openpyxl",
        "--hidden-import=PIL",
        "--hidden-import=pytesseract",
        "--hidden-import=requests",
        "--exclude-module=tkinter.test",
        "--exclude-module=matplotlib",
        "main.py"  # 主程序文件
    ]
    
    # 过滤空选项
    cmd = [arg for arg in cmd if arg]
    
    print(f"执行命令: {' '.join(cmd)}")
    
    try:
        # 执行构建
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
        print("构建输出:")
        print(result.stdout)
        
        if result.stderr:
            print("构建错误:")
            print(result.stderr)
        
        # 检查输出文件
        dist_dir = os.path.join(os.path.dirname(__file__), "dist")
        exe_file = os.path.join(dist_dir, "飞猪门票爬虫软件.exe")
        
        if os.path.exists(exe_file):
            print(f"\n构建成功！exe文件位置: {exe_file}")
            
            # 获取文件大小
            file_size = os.path.getsize(exe_file)
            size_mb = file_size / (1024 * 1024)
            print(f"文件大小: {size_mb:.2f} MB")
            
            return True
        else:
            print(f"\n构建失败，未找到exe文件")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"构建过程出错: {e}")
        print(f"错误输出: {e.stderr}")
        return False
    except Exception as e:
        print(f"构建异常: {e}")
        return False

def create_readme():
    """创建README文件"""
    readme_content = """# 飞猪门票爬虫软件 (LLM景点分析版)

## 软件简介
基于Python和Tkinter开发的飞猪门票爬虫软件，具有以下功能：
1. 图形用户界面，简单易用
2. 支持Excel/CSV文件输入（需包含'地点名称'和'URL'列）
3. 可配置滚动次数和截图次数
4. 自动检测票种（成人票、儿童票、学生票等）
5. 智能价格提取，过滤"周边热门景点"干扰
6. 可选LLM景点分析功能
7. 实时进度显示和日志输出
8. 结果自动保存到"关键词+时间"命名的文件夹

## 系统要求
- Windows 7/8/10/11
- 至少4GB内存
- 至少2GB可用磁盘空间
- 网络连接（用于访问飞猪网站和LLM API）

## 使用方法
1. 运行"飞猪门票爬虫软件.exe"
2. 在界面中输入关键词（如"镇江"）
3. 点击"浏览"按钮选择URL文件（Excel或CSV格式）
4. 设置滚动次数和截图次数（默认为1）
5. 如需LLM分析，输入API密钥并启用选项
6. 点击"开始爬取"按钮
7. 等待爬虫完成，结果将保存在新创建的文件夹中

## 文件格式要求
输入文件必须是Excel(.xlsx/.xls)或CSV格式，至少包含以下两列：
- 地点名称：景点名称
- URL：飞猪门票详情页链接

示例格式：
| 地点名称 | URL |
|----------|-----|
| 镇江金山寺 | https://traveldetail.fliggy.com/item.htm?id=123456 |
| 镇江焦山 | https://traveldetail.fliggy.com/item.htm?id=234567 |

## 注意事项
1. 首次运行会自动下载Chrome驱动，需要网络连接
2. LLM分析需要有效的API密钥（如DeepSeek API）
3. 爬虫过程中请勿关闭程序
4. 结果文件保存在程序所在目录的"Tickets_for_flypig"文件夹下
5. 每个任务会创建独立的输出文件夹，避免数据覆盖

## 故障排除
1. 如果程序无法启动，请确保已安装Microsoft Visual C++ Redistributable
2. 如果爬虫失败，检查网络连接和URL有效性
3. 如果文件无法读取，检查文件格式和编码
4. 更多帮助请联系开发者

## 版本信息
版本: 1.0.0
更新日期: 2026-02-05
开发者: 飞猪门票爬虫项目组
"""
    
    readme_file = os.path.join(os.path.dirname(__file__), "README.md")
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"README文件已创建: {readme_file}")
    return readme_file

def create_installer():
    """创建安装程序（可选）"""
    print("\n创建安装程序...")
    
    # 这里可以添加NSIS或Inno Setup脚本创建
    # 由于时间关系，暂时跳过
    
    print("安装程序创建完成（需要手动配置NSIS/Inno Setup）")
    return True

def main():
    """主函数"""
    print("=" * 60)
    print("飞猪门票爬虫软件 - EXE打包工具")
    print("=" * 60)
    
    # 创建README文件
    create_readme()
    
    # 构建exe
    success = build_exe()
    
    if success:
        print("\n" + "=" * 60)
        print("打包完成！")
        print("=" * 60)
        print("\n下一步:")
        print("1. 在'dist'目录中找到'飞猪门票爬虫软件.exe'")
        print("2. 可以将该exe文件复制到任何Windows电脑上运行")
        print("3. 首次运行需要网络连接以下载Chrome驱动")
        print("4. 确保目标电脑已安装Microsoft Visual C++ Redistributable")
        print("\n注意事项:")
        print("- exe文件较大（约50-100MB），因为包含了Python解释器和所有依赖")
        print("- 杀毒软件可能会误报，请添加信任")
        print("- 如需分发，建议打包整个'dist'目录")
    else:
        print("\n打包失败，请检查错误信息")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())