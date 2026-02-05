# -*- coding: utf-8 -*-
"""
爬虫核心模块
基于"江苏—镇江（OK）/镇江门票爬虫_LLM景点分析版.py"重构
"""

import os
import sys
import re
import time
import random
import json
import base64
import requests
import pandas as pd
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager


class TicketCrawler:
    """门票爬虫核心类"""
    
    def __init__(self, config, logger=None, progress_callback=None):
        """
        初始化爬虫
        
        Args:
            config: 配置字典，包含爬虫参数
            logger: 日志记录器，默认为print
            progress_callback: 进度回调函数，接收进度字典
        """
        self.config = config
        self.logger = logger or self._default_logger
        self.progress_callback = progress_callback
        
        # 提取配置参数
        self.keyword = config.get('keyword', '镇江')
        self.input_file = config.get('input_file', '')
        self.output_dir = config.get('output_dir', '')
        self.scroll_count = config.get('scroll_count', 1)
        self.screenshot_count = config.get('screenshot_count', 1)
        self.max_urls = config.get('max_urls', 1000)
        self.batch_size = config.get('batch_size', 10)
        self.request_delay_min = config.get('request_delay_min', 3)
        self.request_delay_max = config.get('request_delay_max', 6)
        self.scroll_delay_min = config.get('scroll_delay_min', 0.8)
        self.scroll_delay_max = config.get('scroll_delay_max', 1.5)
        self.headless = config.get('headless', False)
        self.use_user_data = config.get('use_user_data', True)
        self.enable_llm = config.get('enable_llm', True)
        self.llm_api_key = config.get('llm_api_key', '')
        self.llm_api_url = config.get('llm_api_url', 'https://api.deepseek.com/v1/chat/completions')
        self.llm_model = config.get('llm_model', 'deepseek-chat')
        self.chrome_user_data = config.get('chrome_user_data', 'chrome_profile')
        
        # 内部状态
        self.driver = None
        self.urls = []
        self.scenic_name_map = {}
        self.master_data = []
        self.completed_indices = []
        self.failed_urls = []
        self.progress = {
            'total_urls': 0,
            'processed_urls': 0,
            'successful_urls': 0,
            'failed_urls': 0,
            'current_url_index': 0,
            'completed_indices': [],
            'failed_urls': []
        }
        
        # 创建输出目录
        self._create_output_dirs()
        
    def _default_logger(self, message, level="INFO"):
        """默认日志记录器"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] [{level}] {message}")
    
    def _create_output_dirs(self):
        """创建输出目录结构"""
        if not self.output_dir:
            # 使用默认输出目录：关键词+时间
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            self.output_dir = os.path.join(os.getcwd(), f"{self.keyword}_{timestamp}")
        
        # 创建主目录和result子目录
        self.result_dir = os.path.join(self.output_dir, "result")
        os.makedirs(self.result_dir, exist_ok=True)
        
        # 创建日志文件路径
        self.log_file = os.path.join(self.output_dir, f"{self.keyword}_爬取日志.txt")
        self.progress_file = os.path.join(self.output_dir, "progress.json")
        self.master_excel = os.path.join(self.result_dir, f"{self.keyword}_门票价格_LLM分析版.xlsx")
        
        self.log(f"输出目录: {self.output_dir}")
        self.log(f"结果目录: {self.result_dir}")
    
    def log(self, message, level="INFO"):
        """记录日志"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}"
        
        # 输出到控制台
        print(log_entry)
        
        # 写入日志文件
        try:
            with open(self.log_file, 'a', encoding='utf-8', errors='replace') as f:
                f.write(log_entry + '\n')
        except Exception as e:
            print(f"写入日志文件失败: {e}")
    
    def load_urls(self):
        """从Excel/CSV文件加载URL"""
        if not os.path.exists(self.input_file):
            self.log(f"输入文件不存在: {self.input_file}", "ERROR")
            return False
        
        try:
            # 根据文件扩展名选择读取方式
            if self.input_file.endswith('.xlsx') or self.input_file.endswith('.xls'):
                df = pd.read_excel(self.input_file)
            elif self.input_file.endswith('.csv'):
                df = pd.read_csv(self.input_file, encoding='utf-8')
            else:
                self.log(f"不支持的文件格式: {self.input_file}", "ERROR")
                return False
            
            # 检查必要的列
            required_columns = ['地点名称', 'URL']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                self.log(f"文件缺少必要列: {missing_columns}", "ERROR")
                return False
            
            # 提取URL和景点名称映射
            self.urls = df['URL'].tolist()
            self.scenic_name_map = dict(zip(df['URL'], df['地点名称']))
            
            # 限制URL数量
            if self.max_urls > 0:
                self.urls = self.urls[:self.max_urls]
            
            self.progress['total_urls'] = len(self.urls)
            self.log(f"成功加载 {len(self.urls)} 个URL")
            return True
            
        except Exception as e:
            self.log(f"加载URL文件失败: {e}", "ERROR")
            return False
    
    def init_driver(self):
        """初始化Chrome驱动"""
        try:
            chrome_options = Options()
            
            # 设置无头模式
            if self.headless:
                chrome_options.add_argument('--headless')
            
            # 设置用户数据目录
            if self.use_user_data:
                user_data_dir = os.path.join(os.getcwd(), self.chrome_user_data)
                os.makedirs(user_data_dir, exist_ok=True)
                chrome_options.add_argument(f'--user-data-dir={user_data_dir}')
                chrome_options.add_argument(f'--profile-directory=SeleniumProfile')
            
            # 其他选项
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # 初始化驱动
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # 设置防检测
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.log("Chrome驱动初始化成功")
            return True
            
        except Exception as e:
            self.log(f"初始化Chrome驱动失败: {e}", "ERROR")
            return False
    
    def close_driver(self):
        """关闭Chrome驱动"""
        if self.driver:
            try:
                self.driver.quit()
                self.log("Chrome驱动已关闭")
            except Exception as e:
                self.log(f"关闭Chrome驱动失败: {e}", "ERROR")
    
    def sanitize_filename(self, name):
        """清理文件名中的非法字符"""
        if not isinstance(name, str):
            name = str(name)
        
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        return name[:100]
    
    def create_url_folder(self, url_index, url, title):
        """为每个URL创建独立文件夹"""
        safe_title = self.sanitize_filename(title)[:50]
        folder_name = f"{url_index:03d}_{safe_title}"
        folder_path = os.path.join(self.result_dir, folder_name)
        os.makedirs(folder_path, exist_ok=True)
        return folder_path
    
    def detect_ticket_buttons(self):
        """检测页面上的票种按钮"""
        selectors = [
            "//*[contains(text(), '成人票')]",
            "//*[contains(text(), '儿童票')]",
            "//*[contains(text(), '学生票')]",
            "//*[contains(text(), '老人票')]",
            "//*[contains(text(), '亲子票')]",
            "//*[contains(text(), '家庭票')]",
            "//*[contains(@class, 'ticket') and contains(@class, 'tab')]",
            "//button[contains(@class, 'tab')]",
        ]
        
        buttons = []
        seen = set()
        
        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.XPATH, selector)
                for elem in elements:
                    if elem.is_displayed() and elem.is_enabled():
                        text = elem.text.strip()
                        if text and len(text) < 20 and text not in seen:
                            seen.add(text)
                            buttons.append({'element': elem, 'text': text})
            except:
                continue
        
        return buttons
    
    def click_button(self, element, text):
        """点击按钮"""
        try:
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            time.sleep(0.5)
            element.click()
            time.sleep(random.uniform(1.5, 2.5))
            return True
        except:
            return False
    
    def capture_screenshots(self, folder_path, ticket_type):
        """截图函数 - 根据配置的滚动次数和拍照次数截图"""
        screenshots = []
        
        for i in range(self.screenshot_count):
            # 滚动到不同位置
            scroll_position = (i * 500) % 2000  # 简单的滚动位置计算
            self.driver.execute_script(f"window.scrollTo(0, {scroll_position});")
            time.sleep(random.uniform(self.scroll_delay_min, self.scroll_delay_max))
            
            filename = f'{ticket_type}_截图_{i+1}.png'
            filepath = os.path.join(folder_path, filename)
            self.driver.save_screenshot(filepath)
            screenshots.append(filepath)
            
            self.log(f"    截图 {i+1}/{self.screenshot_count}: {filename}")
        
        return screenshots
    
    def extract_price_texts(self):
        """改进的价格提取函数：忽略'周边热门景点'后的价格"""
        patterns = [
            "//*[contains(text(), '¥')]",
            "//*[contains(text(), '￥')]",
            "//*[contains(@class, 'price')]",
        ]
        
        texts = []
        for pattern in patterns:
            try:
                elements = self.driver.find_elements(By.XPATH, pattern)
                for elem in elements:
                    try:
                        # 检查元素是否在"周边热门景点"部分内
                        try:
                            # 查找最近的包含"周边热门景点"的祖先元素
                            ancestor_with_surrounding = elem.find_element(By.XPATH, 
                                "./ancestor::*[contains(text(), '周边热门景点') or contains(text(), '周边推荐') or contains(text(), '相关推荐')]")
                            # 如果找到，跳过这个价格元素
                            self.log(f"      跳过'周边热门景点'相关价格: {elem.text[:50]}...")
                            continue
                        except:
                            # 没有找到包含"周边热门景点"的祖先，继续处理
                            pass
                        
                        # 方法2：检查元素文本本身是否包含"周边热门景点"
                        text = elem.text.strip()
                        if not text or len(text) >= 100:
                            continue
                        
                        # 检查文本是否包含"周边热门景点"或类似关键词
                        surrounding_keywords = ['周边热门景点', '周边推荐', '相关推荐', '你可能还喜欢', '猜你喜欢', '热门推荐']
                        if any(keyword in text for keyword in surrounding_keywords):
                            self.log(f"      跳过包含'{keyword}'的价格文本: {text[:50]}...")
                            continue
                        
                        # 方法3：检查元素的父元素或附近元素是否包含这些关键词
                        try:
                            # 获取父元素的文本
                            parent = elem.find_element(By.XPATH, "./..")
                            parent_text = parent.text.strip() if parent.text else ""
                            if any(keyword in parent_text for keyword in surrounding_keywords):
                                self.log(f"      跳过父元素包含'{keyword}'的价格: {text[:50]}...")
                                continue
                        except:
                            pass
                        
                        texts.append(text)
                    except:
                        continue
            except:
                continue
        
        unique = []
        seen = set()
        for text in texts:
            if text not in seen:
                seen.add(text)
                unique.append(text)
        
        return unique[:20]
    
    def parse_prices_from_texts(self, texts, ticket_type):
        """改进的价格解析函数，过滤掉'周边热门景点'相关的价格"""
        prices = []
        for text in texts:
            # 再次检查是否包含"周边热门景点"关键词（以防万一）
            surrounding_keywords = ['周边热门景点', '周边推荐', '相关推荐', '你可能还喜欢', '猜你喜欢', '热门推荐']
            if any(keyword in text for keyword in surrounding_keywords):
                continue
                
            matches = re.findall(r'¥\s*(\d+(?:\.\d+)?)', text)
            for match in matches:
                prices.append({
                    'text': text,
                    'amount': float(match),
                    'currency': 'CNY'
                })
        
        if not prices:
            for text in texts:
                if '优惠价' in text or '起' in text:
                    nums = re.findall(r'(\d+(?:\.\d+)?)', text)
                    for num in nums[:2]:
                        prices.append({
                            'text': text,
                            'amount': float(num),
                            'currency': 'CNY'
                        })
        
        return prices
    
    def extract_text_from_image_tesseract(self, image_path):
        """使用Tesseract OCR提取图片中的文字（备用方案）"""
        try:
            import pytesseract
            from PIL import Image
            
            # 检查Tesseract是否安装
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            
            if text.strip():
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                self.log(f"  Tesseract提取到 {len(lines)} 行文字")
                return '\n'.join(lines)
            else:
                self.log("  Tesseract未提取到文字")
                return ""
                
        except Exception as e:
            self.log(f"  Tesseract OCR失败: {str(e)[:100]}")
            return ""
    
    def extract_text_from_image(self, image_path):
        """统一的OCR文字提取函数，使用Tesseract"""
        self.log(f"  开始OCR提取: {os.path.basename(image_path)}")
        
        text = self.extract_text_from_image_tesseract(image_path)
        
        if not text:
            self.log("  OCR未提取到文字，尝试备用方法")
            # 这里可以添加其他OCR方法
        
        return text
    
    def encode_image(self, image_path):
        """将图片转换为base64"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def analyze_scenic_name_with_llm(self, image_path, page_title):
        """使用LLM分析OCR提取的文字，判断最像景点门票名称"""
        if not self.enable_llm or not self.llm_api_key:
            return {
                'llm_景点名称': page_title,
                'llm_是否为镇江地名': '未知',
                'llm_置信度': 0,
                'llm_分析结果': 'LLM分析未启用'
            }
        
        try:
            # 提取OCR文字
            ocr_text = self.extract_text_from_image(image_path)
            
            if not ocr_text:
                return {
                    'llm_景点名称': page_title,
                    'llm_是否为镇江地名': '未知',
                    'llm_置信度': 0,
                    'llm_分析结果': 'OCR未提取到文字'
                }
            
            # 准备LLM请求
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.llm_api_key}"
            }
            
            prompt = f"""你是一个专业的景点门票分析专家。请分析以下从门票截图提取的文字，判断：
1. 最像哪个景点门票名称（请给出最可能的景点名称）
2. 这个景点是否在镇江地区（回答"是"或"否"或"不确定"）
3. 你的置信度（0-100之间的整数）

页面标题：{page_title}
OCR提取的文字：
{ocr_text[:2000]}

请以JSON格式回答，包含以下字段：
- scenic_name: 景点名称
- is_zhenjiang: 是否为镇江地名（是/否/不确定）
- confidence: 置信度（0-100）
- reasoning: 分析理由

只返回JSON，不要有其他内容。"""
            
            payload = {
                "model": self.llm_model,
                "messages": [
                    {"role": "system", "content": "你是一个专业的景点门票分析专家。"},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1,
                "max_tokens": 500
            }
            
            response = requests.post(self.llm_api_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                
                # 解析JSON响应
                try:
                    llm_result = json.loads(content)
                    return {
                        'llm_景点名称': llm_result.get('scenic_name', page_title),
                        'llm_是否为镇江地名': llm_result.get('is_zhenjiang', '不确定'),
                        'llm_置信度': llm_result.get('confidence', 0),
                        'llm_分析结果': llm_result.get('reasoning', '分析完成')
                    }
                except json.JSONDecodeError:
                    # 如果返回的不是JSON，尝试提取信息
                    return {
                        'llm_景点名称': page_title,
                        'llm_是否为镇江地名': '不确定',
                        'llm_置信度': 50,
                        'llm_分析结果': f"LLM返回非JSON格式: {content[:100]}"
                    }
            else:
                self.log(f"  LLM API请求失败: {response.status_code} - {response.text[:100]}")
                return {
                    'llm_景点名称': page_title,
                    'llm_是否为镇江地名': '未知',
                    'llm_置信度': 0,
                    'llm_分析结果': f'API请求失败: {response.status_code}'
                }
                
        except Exception as e:
            self.log(f"  LLM分析失败: {str(e)[:100]}")
            return {
                'llm_景点名称': page_title,
                'llm_是否为镇江地名': '未知',
                'llm_置信度': 0,
                'llm_分析结果': f'分析失败: {str(e)[:100]}'
            }
    
    def detect_captcha(self):
        """检测验证码"""
        captcha_selectors = [
            "//*[contains(text(), '验证码')]",
            "//*[contains(@class, 'captcha')]",
            "//*[contains(@id, 'captcha')]",
            "//iframe[contains(@src, 'captcha')]"
        ]
        
        for selector in captcha_selectors:
            try:
                elements = self.driver.find_elements(By.XPATH, selector)
                if elements:
                    return True
            except:
                continue
        
        return False
    
    def handle_captcha(self, url):
        """处理验证码"""
        if not self.detect_captcha():
            return True
        
        self.log("  检测到验证码，尝试自动处理...")
        
        # 尝试自动滑动验证码
        try:
            # 查找滑块
            slider_selectors = [
                "//*[contains(@class, 'slider')]",
                "//*[contains(@id, 'slider')]",
                "//div[contains(@class, 'verify')]"
            ]
            
            slider = None
            for selector in slider_selectors:
                try:
                    elements = self.driver.find_elements(By.XPATH, selector)
                    if elements:
                        slider = elements[0]
                        break
                except:
                    continue
            
            if slider:
                # 模拟滑动
                action = ActionChains(self.driver)
                action.click_and_hold(slider)
                action.move_by_offset(300, 0)
                action.release()
                action.perform()
                
                time.sleep(2)
                self.log("  已尝试自动滑动验证码")
                return True
        except Exception as e:
            self.log(f"  自动滑动验证码失败: {e}")
        
        # 如果自动处理失败，等待用户手动处理
        self.log("  请手动处理验证码，程序将在30秒后继续...")
        time.sleep(30)
        
        # 检查是否仍然有验证码
        if self.detect_captcha():
            self.log("  验证码仍未通过，跳过此URL")
            return False
        
        return True
    
    def process_url(self, idx, url):
        """处理单个URL"""
        url_data = {
            'URL': url,
            '页面标题': '',
            '映射景点名称': self.scenic_name_map.get(url, ''),
            'LLM景点名称': '',
            'LLM是否为镇江地名': '',
            'LLM置信度': '',
            'LLM分析结果': '',
            '状态': '失败',
            '处理时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '票种数据': []
        }
        
        try:
            self.driver.get(url)
            time.sleep(random.uniform(self.request_delay_min, self.request_delay_max))
            
            # 处理验证码
            if not self.handle_captcha(url):
                url_data['状态'] = '验证码未通过'
                self.failed_urls.append(url)
                return url_data
            
            current_url = self.driver.current_url
            if 'error' in current_url or 'login' in current_url:
                self.log("  页面需要登录或出现错误")
                url_data['状态'] = '需要登录'
                self.failed_urls.append(url)
                return url_data
            
            title = self.driver.title
            url_data['页面标题'] = title
            
            # 创建独立文件夹
            folder_path = self.create_url_folder(idx+1, url, title)
            
            # 检测票种
            ticket_buttons = self.detect_ticket_buttons()
            
            if not ticket_buttons:
                self.log("  未检测到票种按钮，处理默认视图")
                ticket_buttons = [{'text': '默认', 'element': None}]
            
            url_ticket_data = []
            
            # 处理每个票种
            for btn_info in ticket_buttons:
                btn_text = btn_info['text']
                btn_element = btn_info.get('element')
                
                self.log(f"  处理票种: {btn_text}")
                
                if btn_text != '默认' and btn_element:
                    if not self.click_button(btn_element, btn_text):
                        continue
                
                time.sleep(random.uniform(1.5, 2.5))
                
                # 截图
                screenshots = self.capture_screenshots(folder_path, btn_text)
                
                # 提取价格文本
                price_texts = self.extract_price_texts()
                
                # 解析价格
                parsed_prices = self.parse_prices_from_texts(price_texts, btn_text)
                
                ticket_data = {
                    '票种名称': btn_text,
                    '截图数量': len(screenshots),
                    '截图路径': ' | '.join(screenshots),
                    '原始价格文本': price_texts,
                    '解析价格': parsed_prices,
                    '价格数量': len(parsed_prices)
                }
                url_ticket_data.append(ticket_data)
                
                self.log(f"    检测到 {len(price_texts)} 条价格文本，解析出 {len(parsed_prices)} 个价格")
            
            # LLM分析
            llm_analysis_result = {
                'llm_景点名称': title,
                'llm_是否为镇江地名': '未知',
                'llm_置信度': 0,
                'llm_分析结果': '未分析'
            }
            
            if self.enable_llm and url_ticket_data:
                # 查找第一张截图
                first_ticket = url_ticket_data[0]
                screenshot_paths = first_ticket['截图路径'].split(' | ')
                if screenshot_paths:
                    first_screenshot = screenshot_paths[0]
                    if os.path.exists(first_screenshot):
                        self.log(f"  使用LLM分析截图: {first_screenshot}")
                        llm_analysis_result = self.analyze_scenic_name_with_llm(first_screenshot, title)
            
            url_data['LLM景点名称'] = llm_analysis_result['llm_景点名称']
            url_data['LLM是否为镇江地名'] = llm_analysis_result['llm_是否为镇江地名']
            url_data['LLM置信度'] = llm_analysis_result['llm_置信度']
            url_data['LLM分析结果'] = llm_analysis_result['llm_分析结果']
            url_data['票种数据'] = url_ticket_data
            url_data['状态'] = '成功'
            
            # 保存LLM分析结果到JSON文件
            llm_json_path = os.path.join(folder_path, 'LLM分析结果.json')
            try:
                with open(llm_json_path, 'w', encoding='utf-8') as f:
                    json.dump({
                        'url_index': idx+1,
                        'url': url,
                        'page_title': title,
                        'scenic_name': llm_analysis_result['llm_景点名称'],
                        'is_zhenjiang': llm_analysis_result['llm_是否为镇江地名'],
                        'confidence': llm_analysis_result['llm_置信度'],
                        'reasoning': llm_analysis_result['llm_分析结果'],
                        'ticket_type': url_ticket_data[0]['票种名称'] if url_ticket_data else '默认',
                        'prices': url_ticket_data[0]['解析价格'] if url_ticket_data else []
                    }, f, ensure_ascii=False, indent=2)
                self.log(f"  LLM分析结果已保存: {llm_json_path}")
            except Exception as e:
                self.log(f"  保存LLM分析结果失败: {str(e)[:100]}")
            
            return url_data
            
        except Exception as e:
            error_msg = str(e)[:200]
            self.log(f"  处理失败: {error_msg}")
            url_data['状态'] = f'失败: {error_msg}'
            self.failed_urls.append(url)
            return url_data
    
    def save_progress(self):
        """保存进度"""
        progress_data = {
            'total_urls': self.progress['total_urls'],
            'processed_urls': len(self.completed_indices),
            'successful_urls': len(self.completed_indices) - len(self.failed_urls),
            'failed_urls': len(self.failed_urls),
            'current_url_index': len(self.completed_indices),
            'completed_indices': self.completed_indices,
            'failed_urls': self.failed_urls,
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        try:
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(progress_data, f, ensure_ascii=False, indent=2)
            self.log(f"进度已保存: {len(self.completed_indices)}/{self.progress['total_urls']}")
            return True
        except Exception as e:
            self.log(f"保存进度失败: {e}", "ERROR")
            return False
    
    def save_temp_results(self):
        """保存临时结果"""
        try:
            # 准备数据
            excel_data = []
            for data in self.master_data:
                row = data.copy()
                # 处理票种数据
                if '票种数据' in row:
                    ticket_info = []
                    for ticket in row['票种数据']:
                        ticket_info.append(f"{ticket['票种名称']}: {len(ticket['解析价格'])}个价格")
                    row['票种信息'] = ' | '.join(ticket_info)
                    del row['票种数据']
                excel_data.append(row)
            
            # 保存临时总表
            temp_excel_path = os.path.join(self.output_dir, f'临时总表_{len(self.completed_indices)}.xlsx')
            df_temp = pd.DataFrame(excel_data)
            df_temp.to_excel(temp_excel_path, index=False)
            self.log(f"临时总表已保存: {temp_excel_path}")
            return True
            
        except Exception as e:
            self.log(f"保存临时结果失败: {e}", "ERROR")
            return False
    
    def save_final_results(self):
        """保存最终结果"""
        try:
            # 准备数据
            excel_data = []
            for data in self.master_data:
                row = data.copy()
                # 处理票种数据
                if '票种数据' in row:
                    ticket_info = []
                    for ticket in row['票种数据']:
                        ticket_info.append(f"{ticket['票种名称']}: {len(ticket['解析价格'])}个价格")
                    row['票种信息'] = ' | '.join(ticket_info)
                    del row['票种数据']
                excel_data.append(row)
            
            # 保存最终总表
            df_final = pd.DataFrame(excel_data)
            df_final.to_excel(self.master_excel, index=False)
            self.log(f"最终结果已保存: {self.master_excel}")
            
            # 保存汇总统计
            stats = {
                'total_urls': self.progress['total_urls'],
                'successful_urls': len(self.completed_indices) - len(self.failed_urls),
                'failed_urls': len(self.failed_urls),
                'start_time': self.progress.get('start_time', ''),
                'end_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'output_dir': self.output_dir
            }
            
            stats_file = os.path.join(self.output_dir, '统计信息.json')
            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)
            
            self.log(f"统计信息已保存: {stats_file}")
            return True
            
        except Exception as e:
            self.log(f"保存最终结果失败: {e}", "ERROR")
            return False
    
    def run(self):
        """运行爬虫"""
        self.log("=== 开始爬虫任务 ===")
        self.log(f"关键词: {self.keyword}")
        self.log(f"输入文件: {self.input_file}")
        self.log(f"输出目录: {self.output_dir}")
        
        # 记录开始时间
        self.progress['start_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 加载URL
        if not self.load_urls():
            return False
        
        # 初始化驱动
        if not self.init_driver():
            return False
        
        try:
            # 主爬取循环
            for idx, url in enumerate(self.urls):
                if idx in self.completed_indices:
                    self.log(f"跳过已处理的链接 {idx+1}/{len(self.urls)}: {url}")
                    continue
                
                self.log(f"处理链接 {idx+1}/{len(self.urls)}: {url}")
                
                # 处理URL
                url_data = self.process_url(idx, url)
                self.master_data.append(url_data)
                self.completed_indices.append(idx)
                
                # 更新进度
                self.progress['processed_urls'] = len(self.completed_indices)
                self.progress['successful_urls'] = len(self.completed_indices) - len(self.failed_urls)
                self.progress['failed_urls'] = len(self.failed_urls)
                self.progress['current_url_index'] = idx
                
                # 调用进度回调
                if self.progress_callback:
                    try:
                        # 计算百分比
                        total = self.progress['total_urls']
                        processed = self.progress['processed_urls']
                        percent = (processed / total * 100) if total > 0 else 0
                        
                        progress_data = {
                            'percent': percent,
                            'current': processed,
                            'total': total,
                            'successful': self.progress['successful_urls'],
                            'failed': self.progress['failed_urls'],
                            'current_url': url,
                            'current_url_index': idx
                        }
                        self.progress_callback(progress_data)
                    except Exception as e:
                        self.log(f"调用进度回调失败: {e}", "WARNING")
                
                # 定期保存进度
                if (idx + 1) % self.batch_size == 0 or idx == len(self.urls) - 1:
                    self.save_progress()
                    self.save_temp_results()
            
            # 保存最终结果
            self.save_final_results()
            
            self.log("=== 爬虫任务完成 ===")
            self.log(f"成功处理: {len(self.completed_indices) - len(self.failed_urls)}/{len(self.urls)}")
            self.log(f"失败: {len(self.failed_urls)}")
            
            return True
            
        except KeyboardInterrupt:
            self.log("用户中断爬虫任务", "WARNING")
            self.save_progress()
            self.save_temp_results()
            return False
        except Exception as e:
            self.log(f"爬虫任务异常终止: {e}", "ERROR")
            self.save_progress()
            self.save_temp_results()
            return False
        finally:
            self.close_driver()


def test_crawler():
    """测试爬虫"""
    config = {
        'keyword': '测试',
        'input_file': 'test.xlsx',
        'output_dir': 'test_output',
        'scroll_count': 1,
        'screenshot_count': 1,
        'max_urls': 5,
        'batch_size': 2,
        'headless': False,
        'enable_llm': False
    }
    
    crawler = TicketCrawler(config)
    crawler.run()


if __name__ == "__main__":
    test_crawler()