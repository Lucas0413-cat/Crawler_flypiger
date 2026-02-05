# -*- coding: utf-8 -*-
"""
工具模块
包含通用的工具函数
"""

import os
import sys
import json
import re
import pandas as pd
from datetime import datetime
import hashlib
import base64
import shutil


def validate_file_format(filepath):
    """
    验证文件格式
    
    Args:
        filepath: 文件路径
        
    Returns:
        tuple: (是否有效, 错误信息)
    """
    if not os.path.exists(filepath):
        return False, f"文件不存在: {filepath}"
    
    # 检查文件扩展名
    valid_extensions = ['.xlsx', '.xls', '.csv']
    ext = os.path.splitext(filepath)[1].lower()
    
    if ext not in valid_extensions:
        return False, f"不支持的文件格式: {ext}，支持格式: {', '.join(valid_extensions)}"
    
    # 检查文件大小
    file_size = os.path.getsize(filepath)
    if file_size == 0:
        return False, "文件为空"
    
    if file_size > 100 * 1024 * 1024:  # 100MB
        return False, "文件过大（超过100MB）"
    
    return True, "文件格式有效"


def validate_file_content(filepath):
    """
    验证文件内容（检查必要的列）
    
    Args:
        filepath: 文件路径
        
    Returns:
        tuple: (是否有效, 错误信息, DataFrame)
    """
    try:
        # 根据文件扩展名选择读取方式
        if filepath.endswith('.xlsx') or filepath.endswith('.xls'):
            df = pd.read_excel(filepath)
        elif filepath.endswith('.csv'):
            # 尝试多种编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin1']
            df = None
            for encoding in encodings:
                try:
                    df = pd.read_csv(filepath, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                return False, "无法读取CSV文件（编码问题）", None
        else:
            return False, f"不支持的文件格式: {os.path.splitext(filepath)[1]}", None
        
        # 检查必要的列
        required_columns = ['地点名称', 'URL']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            # 尝试查找相似的列名
            suggestions = {}
            for missing_col in missing_columns:
                similar_cols = find_similar_columns(df.columns, missing_col)
                if similar_cols:
                    suggestions[missing_col] = similar_cols
            
            error_msg = f"文件缺少必要列: {missing_columns}"
            if suggestions:
                error_msg += f"\n建议的列名: {suggestions}"
            
            return False, error_msg, None
        
        # 检查数据行数
        if len(df) == 0:
            return False, "文件没有数据行", None
        
        # 检查URL格式
        url_pattern = re.compile(r'^https?://')
        invalid_urls = []
        
        for idx, url in enumerate(df['URL']):
            if not isinstance(url, str) or not url_pattern.match(str(url)):
                invalid_urls.append((idx + 2, url))  # +2 因为Excel行号从1开始，标题行占1行
        
        if invalid_urls:
            error_msg = f"发现 {len(invalid_urls)} 个无效URL（行号:URL）: "
            error_msg += ', '.join([f"{row}:{url[:30]}..." for row, url in invalid_urls[:5]])
            if len(invalid_urls) > 5:
                error_msg += f" ... 等{len(invalid_urls)}个"
            
            return False, error_msg, None
        
        return True, f"文件内容有效，共 {len(df)} 行数据", df
        
    except Exception as e:
        return False, f"读取文件失败: {str(e)[:200]}", None


def find_similar_columns(columns, target):
    """
    在列名中查找相似的列
    
    Args:
        columns: 列名列表
        target: 目标列名
        
    Returns:
        list: 相似的列名列表
    """
    target_lower = target.lower()
    similar = []
    
    for col in columns:
        col_lower = str(col).lower()
        if target_lower in col_lower or col_lower in target_lower:
            similar.append(col)
        elif levenshtein_distance(target_lower, col_lower) <= 2:
            similar.append(col)
    
    return similar


def levenshtein_distance(s1, s2):
    """
    计算两个字符串的编辑距离
    
    Args:
        s1: 字符串1
        s2: 字符串2
        
    Returns:
        int: 编辑距离
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def create_output_directory(keyword, base_dir=None):
    """
    创建输出目录
    
    Args:
        keyword: 关键词
        base_dir: 基础目录，默认为当前目录
        
    Returns:
        str: 创建的目录路径
    """
    if base_dir is None:
        base_dir = os.getcwd()
    
    # 清理关键词中的非法字符
    safe_keyword = re.sub(r'[<>:"/\\|?*]', '_', keyword)
    
    # 添加时间戳
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    dir_name = f"{safe_keyword}_{timestamp}"
    
    # 创建目录
    output_dir = os.path.join(base_dir, dir_name)
    result_dir = os.path.join(output_dir, "result")
    
    os.makedirs(result_dir, exist_ok=True)
    
    return output_dir


def get_file_hash(filepath, algorithm='md5'):
    """
    计算文件哈希值
    
    Args:
        filepath: 文件路径
        algorithm: 哈希算法（md5, sha1, sha256）
        
    Returns:
        str: 哈希值
    """
    if not os.path.exists(filepath):
        return None
    
    hash_func = getattr(hashlib, algorithm, hashlib.md5)
    
    with open(filepath, 'rb') as f:
        file_hash = hash_func()
        chunk = f.read(8192)
        while chunk:
            file_hash.update(chunk)
            chunk = f.read(8192)
    
    return file_hash.hexdigest()


def format_file_size(size_bytes):
    """
    格式化文件大小
    
    Args:
        size_bytes: 字节数
        
    Returns:
        str: 格式化后的文件大小
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


def backup_file(filepath, backup_dir='backups'):
    """
    备份文件
    
    Args:
        filepath: 文件路径
        backup_dir: 备份目录
        
    Returns:
        str: 备份文件路径，失败返回None
    """
    if not os.path.exists(filepath):
        return None
    
    try:
        # 创建备份目录
        os.makedirs(backup_dir, exist_ok=True)
        
        # 生成备份文件名
        filename = os.path.basename(filepath)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f"{os.path.splitext(filename)[0]}_{timestamp}{os.path.splitext(filename)[1]}"
        backup_path = os.path.join(backup_dir, backup_name)
        
        # 复制文件
        shutil.copy2(filepath, backup_path)
        
        return backup_path
    except Exception as e:
        print(f"备份文件失败: {e}")
        return None


def encrypt_text(text, key=None):
    """
    加密文本（简单base64编码）
    
    Args:
        text: 要加密的文本
        key: 密钥（未使用，为了接口一致性）
        
    Returns:
        str: 加密后的文本
    """
    if not text:
        return ""
    
    try:
        encoded = base64.b64encode(text.encode('utf-8')).decode('utf-8')
        return f"encrypted:{encoded}"
    except:
        return text


def decrypt_text(encrypted_text, key=None):
    """
    解密文本
    
    Args:
        encrypted_text: 加密的文本
        key: 密钥（未使用，为了接口一致性）
        
    Returns:
        str: 解密后的文本
    """
    if not encrypted_text:
        return ""
    
    if encrypted_text.startswith("encrypted:"):
        encoded = encrypted_text[10:]
        try:
            decoded = base64.b64decode(encoded).decode('utf-8')
            return decoded
        except:
            return ""
    
    return encrypted_text


def validate_config(config):
    """
    验证配置
    
    Args:
        config: 配置字典
        
    Returns:
        tuple: (是否有效, 错误信息列表)
    """
    errors = []
    
    # 检查必要字段
    required_fields = ['keyword', 'input_file', 'output_dir']
    for field in required_fields:
        if not config.get(field):
            errors.append(f"缺少必要字段: {field}")
    
    # 检查文件存在性
    input_file = config.get('input_file', '')
    if input_file and not os.path.exists(input_file):
        errors.append(f"输入文件不存在: {input_file}")
    
    # 检查数值范围
    scroll_count = config.get('scroll_count', 1)
    if scroll_count < 1 or scroll_count > 10:
        errors.append("滚动次数必须在1-10之间")
    
    screenshot_count = config.get('screenshot_count', 1)
    if screenshot_count < 1 or screenshot_count > 10:
        errors.append("拍照次数必须在1-10之间")
    
    max_urls = config.get('max_urls', 1000)
    if max_urls < 1 or max_urls > 10000:
        errors.append("最大URL数量必须在1-10000之间")
    
    # 检查API配置
    if config.get('enable_llm', False) and not config.get('llm_api_key'):
        errors.append("启用LLM分析需要设置API密钥")
    
    return len(errors) == 0, errors


def format_duration(seconds):
    """
    格式化时间间隔
    
    Args:
        seconds: 秒数
        
    Returns:
        str: 格式化后的时间
    """
    if seconds < 60:
        return f"{seconds:.1f}秒"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}分钟"
    elif seconds < 86400:
        hours = seconds / 3600
        return f"{hours:.1f}小时"
    else:
        days = seconds / 86400
        return f"{days:.1f}天"


def get_system_info():
    """
    获取系统信息
    
    Returns:
        dict: 系统信息
    """
    import platform
    
    info = {
        'platform': platform.platform(),
        'system': platform.system(),
        'release': platform.release(),
        'version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': platform.python_version(),
        'python_implementation': platform.python_implementation(),
    }
    
    return info


def check_dependencies():
    """
    检查依赖包
    
    Returns:
        tuple: (是否满足, 缺失的包列表)
    """
    required_packages = [
        'selenium',
        'pandas',
        'requests',
        'webdriver-manager',
        'openpyxl',  # 用于Excel读写
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    return len(missing_packages) == 0, missing_packages


def install_dependencies(packages=None):
    """
    安装依赖包
    
    Args:
        packages: 要安装的包列表，默认为所有必需包
        
    Returns:
        bool: 是否安装成功
    """
    import subprocess
    import sys
    
    if packages is None:
        satisfied, missing = check_dependencies()
        packages = missing
    
    if not packages:
        return True
    
    print(f"正在安装依赖包: {', '.join(packages)}")
    
    try:
        # 使用pip安装
        for package in packages:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        
        print("依赖包安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"安装依赖包失败: {e}")
        return False


def create_sample_input_file(output_path='sample_input.xlsx'):
    """
    创建示例输入文件
    
    Args:
        output_path: 输出文件路径
        
    Returns:
        bool: 是否创建成功
    """
    try:
        # 创建示例数据
        data = {
            '地点名称': [
                '镇江金山寺',
                '镇江焦山',
                '镇江北固山',
                '镇江博物馆',
                '镇江茅山'
            ],
            'URL': [
                'https://traveldetail.fliggy.com/item.htm?id=123456',
                'https://traveldetail.fliggy.com/item.htm?id=234567',
                'https://traveldetail.fliggy.com/item.htm?id=345678',
                'https://traveldetail.fliggy.com/item.htm?id=456789',
                'https://traveldetail.fliggy.com/item.htm?id=567890'
            ],
            '备注': [
                '著名佛教寺庙',
                '长江中的岛屿',
                '三国历史名山',
                '历史文化博物馆',
                '道教名山'
            ]
        }
        
        df = pd.DataFrame(data)
        
        # 保存文件
        if output_path.endswith('.xlsx') or output_path.endswith('.xls'):
            df.to_excel(output_path, index=False)
        elif output_path.endswith('.csv'):
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
        else:
            output_path = output_path + '.xlsx'
            df.to_excel(output_path, index=False)
        
        print(f"示例文件已创建: {output_path}")
        return True
        
    except Exception as e:
        print(f"创建示例文件失败: {e}")
        return False


def test_utils():
    """测试工具函数"""
    print("=== 测试工具函数 ===")
    
    # 测试文件格式验证
    test_file = "test.xlsx"
    valid, msg = validate_file_format(test_file)
    print(f"文件格式验证: {valid}, {msg}")
    
    # 测试输出目录创建
    output_dir = create_output_directory("测试关键词")
    print(f"创建的输出目录: {output_dir}")
    
    # 测试文件大小格式化
    print(f"文件大小格式化: {format_file_size(1024)}")
    print(f"文件大小格式化: {format_file_size(1024 * 1024)}")
    print(f"文件大小格式化: {format_file_size(1024 * 1024 * 1024)}")
    
    # 测试时间格式化
    print(f"时间格式化: {format_duration(30)}")
    print(f"时间格式化: {format_duration(3600)}")
    print(f"时间格式化: {format_duration(86400)}")
    
    # 测试加密解密
    text = "测试文本"
    encrypted = encrypt_text(text)
    decrypted = decrypt_text(encrypted)
    print(f"加密解密测试: '{text}' -> '{encrypted}' -> '{decrypted}'")
    
    # 测试配置验证
    config = {
        'keyword': '测试',
        'input_file': 'test.xlsx',
        'output_dir': 'test_output'
    }
    valid, errors = validate_config(config)
    print(f"配置验证: {valid}, 错误: {errors}")
    
    # 测试系统信息
    info = get_system_info()
    print(f"系统信息: {info['platform']}")
    
    # 测试依赖检查
    satisfied, missing = check_dependencies()
    print(f"依赖检查: 满足={satisfied}, 缺失={missing}")
    
    print("=== 测试完成 ===")


if __name__ == "__main__":
    test_utils()