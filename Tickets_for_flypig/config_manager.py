# -*- coding: utf-8 -*-
"""
配置管理模块
负责全局配置和项目配置的保存、加载和管理
"""

import os
import sys
import json
import base64
from datetime import datetime

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, app_name="TicketCrawler"):
        self.app_name = app_name
        self.config_dir = self.get_config_dir()
        self.global_config_file = os.path.join(self.config_dir, "settings.json")
        self.global_config = self.load_global_config()
        
    def get_config_dir(self):
        """获取配置目录"""
        # Windows: %APPDATA%\TicketCrawler
        # Linux/Mac: ~/.config/TicketCrawler
        if sys.platform == "win32":
            appdata = os.getenv('APPDATA')
            if not appdata:
                appdata = os.path.join(os.path.expanduser('~'), 'AppData', 'Roaming')
            config_dir = os.path.join(appdata, self.app_name)
        else:
            config_dir = os.path.join(os.path.expanduser('~'), '.config', self.app_name)
            
        os.makedirs(config_dir, exist_ok=True)
        return config_dir
        
    def load_global_config(self):
        """加载全局配置"""
        default_config = self.get_default_global_config()
        
        if os.path.exists(self.global_config_file):
            try:
                with open(self.global_config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                # 合并配置（用户配置覆盖默认配置）
                return self.merge_configs(default_config, user_config)
            except Exception as e:
                print(f"加载全局配置失败: {e}, 使用默认配置")
                return default_config
        else:
            return default_config
            
    def save_global_config(self):
        """保存全局配置"""
        try:
            # 更新最后使用时间
            self.global_config['last_used'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            with open(self.global_config_file, 'w', encoding='utf-8') as f:
                json.dump(self.global_config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存全局配置失败: {e}")
            return False
            
    def get_default_global_config(self):
        """获取默认全局配置"""
        return {
            "version": "1.0",
            "last_used": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "ui_settings": {
                "window_width": 1200,
                "window_height": 800,
                "theme": "default",
                "font_size": 10,
                "auto_save_config": True,
                "auto_load_last_config": True
            },
            "crawler_defaults": {
                "keyword": "镇江",
                "scroll_count": 1,
                "screenshot_count": 1,
                "max_urls": 1000,
                "batch_size": 10,
                "request_delay_min": 3,
                "request_delay_max": 6,
                "scroll_delay_min": 0.8,
                "scroll_delay_max": 1.5,
                "headless": False,
                "use_user_data": True,
                "enable_llm": True,
                "llm_api_url": "https://api.deepseek.com/v1/chat/completions",
                "llm_model": "deepseek-chat"
            },
            "paths": {
                "last_input_file": "",
                "last_output_dir": "",
                "chrome_user_data": "chrome_profile",
                "tesseract_path": "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
            },
            "api_keys": {
                "llm_api_key": ""
            },
            "recent_files": []
        }
        
    def merge_configs(self, default, user):
        """合并配置"""
        result = default.copy()
        
        def deep_merge(base, update):
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    deep_merge(base[key], value)
                else:
                    base[key] = value
                    
        deep_merge(result, user)
        return result
        
    def get_ui_setting(self, key, default=None):
        """获取UI设置"""
        return self.global_config.get('ui_settings', {}).get(key, default)
        
    def set_ui_setting(self, key, value):
        """设置UI设置"""
        if 'ui_settings' not in self.global_config:
            self.global_config['ui_settings'] = {}
        self.global_config['ui_settings'][key] = value
        
    def get_crawler_default(self, key, default=None):
        """获取爬虫默认设置"""
        return self.global_config.get('crawler_defaults', {}).get(key, default)
        
    def set_crawler_default(self, key, value):
        """设置爬虫默认设置"""
        if 'crawler_defaults' not in self.global_config:
            self.global_config['crawler_defaults'] = {}
        self.global_config['crawler_defaults'][key] = value
        
    def get_path(self, key, default=None):
        """获取路径设置"""
        return self.global_config.get('paths', {}).get(key, default)
        
    def set_path(self, key, value):
        """设置路径"""
        if 'paths' not in self.global_config:
            self.global_config['paths'] = {}
        self.global_config['paths'][key] = value
        
    def get_api_key(self, key, default=""):
        """获取API密钥"""
        encrypted_key = self.global_config.get('api_keys', {}).get(key, default)
        return self.decrypt_api_key(encrypted_key)
        
    def set_api_key(self, key, value):
        """设置API密钥"""
        if 'api_keys' not in self.global_config:
            self.global_config['api_keys'] = {}
        encrypted_value = self.encrypt_api_key(value)
        self.global_config['api_keys'][key] = encrypted_value
        
    def encrypt_api_key(self, key):
        """加密API密钥（简单base64编码）"""
        if not key:
            return ""
        try:
            encoded = base64.b64encode(key.encode('utf-8')).decode('utf-8')
            return f"encrypted:{encoded}"
        except:
            return key
            
    def decrypt_api_key(self, encrypted_key):
        """解密API密钥"""
        if not encrypted_key:
            return ""
        if encrypted_key.startswith("encrypted:"):
            encoded = encrypted_key[10:]
            try:
                decoded = base64.b64decode(encoded).decode('utf-8')
                return decoded
            except:
                return ""
        return encrypted_key
        
    def add_recent_file(self, filepath):
        """添加最近文件"""
        if 'recent_files' not in self.global_config:
            self.global_config['recent_files'] = []
            
        recent_files = self.global_config['recent_files']
        
        # 如果文件已存在，先移除
        if filepath in recent_files:
            recent_files.remove(filepath)
            
        # 添加到开头
        recent_files.insert(0, filepath)
        
        # 限制数量（最多10个）
        if len(recent_files) > 10:
            recent_files = recent_files[:10]
            
        self.global_config['recent_files'] = recent_files
        
    def get_recent_files(self):
        """获取最近文件列表"""
        recent_files = self.global_config.get('recent_files', [])
        # 过滤不存在的文件
        return [f for f in recent_files if os.path.exists(f)]


class ProjectConfig:
    """项目配置"""
    
    def __init__(self, project_dir):
        self.project_dir = project_dir
        self.config_file = os.path.join(project_dir, "config.json")
        self.progress_file = os.path.join(project_dir, "progress.json")
        self.config = self.load_config()
        
    def load_config(self):
        """加载项目配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载项目配置失败: {e}")
                
        # 返回默认配置
        return {
            "project_name": os.path.basename(self.project_dir),
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "completed_at": None,
            "status": "pending",
            "config": {},
            "progress": {
                "total_urls": 0,
                "processed_urls": 0,
                "successful_urls": 0,
                "failed_urls": 0,
                "current_url_index": 0
            },
            "statistics": {
                "start_time": None,
                "end_time": None,
                "total_duration": None
            }
        }
        
    def save_config(self):
        """保存项目配置"""
        try:
            os.makedirs(self.project_dir, exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存项目配置失败: {e}")
            return False
            
    def update_progress(self, progress_data):
        """更新进度"""
        if 'progress' not in self.config:
            self.config['progress'] = {}
        self.config['progress'].update(progress_data)
        
    def update_statistics(self, stats_data):
        """更新统计信息"""
        if 'statistics' not in self.config:
            self.config['statistics'] = {}
        self.config['statistics'].update(stats_data)
        
    def set_status(self, status):
        """设置项目状态"""
        self.config['status'] = status
        if status == "completed":
            self.config['completed_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
    def get_crawler_config(self):
        """获取爬虫配置"""
        return self.config.get('config', {})
        
    def set_crawler_config(self, config):
        """设置爬虫配置"""
        self.config['config'] = config
        
    def save_progress(self, progress_data):
        """保存进度到单独文件"""
        try:
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(progress_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存进度文件失败: {e}")
            return False
            
    def load_progress(self):
        """从文件加载进度"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {}


def validate_config(config):
    """验证配置"""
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
    if config.get('scroll_count', 1) < 1 or config.get('scroll_count', 1) > 10:
        errors.append("滚动次数必须在1-10之间")
        
    if config.get('screenshot_count', 1) < 1 or config.get('screenshot_count', 1) > 10:
        errors.append("拍照次数必须在1-10之间")
        
    # 检查API配置
    if config.get('enable_llm', False) and not config.get('llm_api_key'):
        errors.append("启用LLM分析需要设置API密钥")
        
    return errors


def create_default_config_file():
    """创建默认配置文件"""
    config_manager = ConfigManager()
    config_manager.save_global_config()
    return config_manager.global_config_file


if __name__ == "__main__":
    # 测试配置管理器
    cm = ConfigManager()
    print(f"配置目录: {cm.config_dir}")
    print(f"配置文件: {cm.global_config_file}")
    
    # 测试API密钥加密
    test_key = "sk-test123456"
    encrypted = cm.encrypt_api_key(test_key)
    decrypted = cm.decrypt_api_key(encrypted)
    print(f"原始密钥: {test_key}")
    print(f"加密后: {encrypted}")
    print(f"解密后: {decrypted}")
    print(f"匹配: {test_key == decrypted}")