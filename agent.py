import os
import sys
import json
import subprocess
import requests
import time
import threading
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import shutil
import ctypes

# 设置控制台代码页为UTF-8（解决中文乱码）
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 设置工作目录为脚本所在目录
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# Windows控制台颜色支持
try:
    import colorama
    colorama.init()
    GREEN = colorama.Fore.GREEN
    RED = colorama.Fore.RED
    YELLOW = colorama.Fore.YELLOW
    CYAN = colorama.Fore.CYAN
    MAGENTA = colorama.Fore.MAGENTA
    WHITE = colorama.Fore.WHITE
    RESET = colorama.Style.RESET_ALL
except ImportError:
    GREEN = RED = YELLOW = CYAN = MAGENTA = WHITE = RESET = ""

def hide_file_or_folder(path: str):
    """在Windows上隐藏文件或文件夹"""
    if sys.platform == "win32":
        try:
            ctypes.windll.kernel32.SetFileAttributesW(path, 2)
            return True
        except:
            return False
    return False

class ThinkingAnimation:
    """思考动画类"""
    
    def __init__(self):
        self.animation_chars = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self.stop_animation = False
        self.animation_thread = None
        self.start_time = None
        self.is_running = False
        
    def animate(self):
        """运行动画"""
        i = 0
        while not self.stop_animation and self.is_running:
            elapsed = time.time() - self.start_time
            char = self.animation_chars[i % len(self.animation_chars)]
            try:
                print(f"\r{CYAN}🤔 思考中 {char} ({elapsed:.1f}秒){RESET}", end="", flush=True)
            except:
                pass
            i += 1
            time.sleep(0.1)
    
    def start(self):
        """开始动画"""
        if self.is_running:
            self.stop()
        self.stop_animation = False
        self.start_time = time.time()
        self.is_running = True
        self.animation_thread = threading.Thread(target=self.animate, daemon=True)
        self.animation_thread.start()
    
    def stop(self) -> float:
        """停止动画并返回耗时"""
        self.stop_animation = True
        self.is_running = False
        if self.animation_thread and self.animation_thread.is_alive():
            self.animation_thread.join(timeout=0.5)
        elapsed = time.time() - self.start_time if self.start_time else 0
        try:
            print("\r" + " " * 60 + "\r", end="", flush=True)
        except:
            pass
        return elapsed

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path=".config.json"):
        self.config_path = config_path
        self.config = self.load_config()
        
    def load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if not os.path.exists(self.config_path):
            print(f"{YELLOW}配置文件不存在，创建默认配置{RESET}")
            self.create_default_config()
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"{RED}加载配置文件失败: {e}{RESET}")
            sys.exit(1)
    
    def create_default_config(self):
        """创建默认配置文件"""
        default_config = {
            "ollama": {
                "base_url": "http://localhost:11434",
                "timeout": 30,
                "stream": False
            },
            "model": {
                "name": "qwen2.5:1.5b",
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40,
                "num_predict": 512,
                "repeat_penalty": 1.1
            },
            "agent": {
                "name": "LocalAgent",
                "version": "1.0.0",
                "max_file_size_mb": 10,
                "max_output_lines": 1000,
                "command_timeout": 30,
                "enable_logging": False,
                "log_level": "INFO",
                "auto_check_model": True
            },
            "security": {
                "dangerous_commands": ["del", "rm", "format", "rd", "remove"],
                "allowed_extensions": ["txt", "py", "json", "md", "csv", "xml", "yaml", "yml"],
                "blocked_paths": ["C:\\Windows", "C:\\Program Files"],
                "require_confirmation": True,
                "max_command_length": 500,
                "allow_file_deletion": False,
                "allow_file_modification": False,
                "allow_file_creation": False,
                "allow_folder_deletion": False,
                "allow_folder_creation": False
            },
            "ui": {
                "enable_colors": True,
                "show_thinking_animation": True,
                "show_timings": True,
                "banner_enabled": True,
                "prompt_symbol": "$",
                "date_format": "%Y-%m-%d %H:%M:%S"
            },
            "file_operations": {
                "default_encoding": "utf-8",
                "create_backup": True,
                "backup_folder": ".Backup",
                "backup_suffix": "",
                "show_file_preview": True,
                "preview_lines": 20,
                "show_delete_preview": True,
                "hide_backup_folder": True
            },
            "paths": {
                "working_directory": os.getcwd(),
                "config_directory": os.getcwd()
            }
        }
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        print(f"{GREEN}✓ 已创建默认配置文件: {self.config_path}{RESET}")
    
    def get_model_name(self) -> str:
        """获取当前模型名称"""
        return self.config["model"]["name"]

class HooksManager:
    """Hooks配置管理器"""
    
    def __init__(self, hooks_path=".hooks.json"):
        self.hooks_path = hooks_path
        self.hooks = self.load_hooks()
    
    def load_hooks(self) -> Dict[str, Any]:
        """加载hooks配置文件"""
        if not os.path.exists(self.hooks_path):
            return {"enabled": False, "auto_tasks": []}
        
        try:
            with open(self.hooks_path, 'r', encoding='utf-8') as f:
                hooks = json.load(f)
                print(f"{GREEN}✓ 已加载 .hooks.json 配置文件{RESET}")
                return hooks
        except Exception as e:
            print(f"{RED}加载 .hooks.json 失败: {e}{RESET}")
            return {"enabled": False, "auto_tasks": []}
    
    def is_enabled(self) -> bool:
        """检查hooks是否启用"""
        return self.hooks.get("enabled", False)
    
    def get_auto_tasks(self) -> List[str]:
        """获取自动任务列表"""
        return self.hooks.get("auto_tasks", [])
    
    def get_custom_instructions(self) -> str:
        """获取自定义指令"""
        return self.hooks.get("custom_instructions", "")
    
    def run_on_startup(self) -> bool:
        """是否在启动时运行"""
        return self.hooks.get("on_startup", True)
    
    def tasks_before_prompt(self) -> bool:
        """是否在显示提示符前执行任务"""
        return self.hooks.get("tasks_before_prompt", True)

class ModelChecker:
    """模型检查器"""
    
    @staticmethod
    def check_ollama_service(base_url="http://localhost:11434") -> Tuple[bool, str]:
        """检查Ollama服务是否运行"""
        try:
            response = requests.get(f"{base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                return True, "Ollama服务运行正常"
            return False, f"Ollama服务响应异常: {response.status_code}"
        except requests.exceptions.ConnectionError:
            return False, "无法连接到Ollama服务，请确保Ollama正在运行"
        except Exception as e:
            return False, f"检查Ollama服务失败: {str(e)}"
    
    @staticmethod
    def check_model_available(model_name: str, base_url="http://localhost:11434") -> Tuple[bool, str]:
        """检查指定模型是否可用"""
        try:
            response = requests.get(f"{base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                available_models = [m["name"] for m in models]
                
                if model_name in available_models:
                    return True, f"模型 {model_name} 可用"
                else:
                    return False, f"模型 {model_name} 未安装"
            return False, "无法获取模型列表"
        except Exception as e:
            return False, f"检查模型失败: {str(e)}"
    
    @staticmethod
    def test_model_response(model_name: str, base_url="http://localhost:11434") -> Tuple[bool, str, float]:
        """测试模型响应"""
        try:
            url = f"{base_url}/api/generate"
            payload = {
                "model": model_name,
                "prompt": "回复：OK",
                "stream": False,
                "options": {
                    "num_predict": 5
                }
            }
            
            start_time = time.time()
            response = requests.post(url, json=payload, timeout=10)
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                return True, f"模型响应正常 ({elapsed:.1f}秒)", elapsed
            return False, f"模型响应异常", elapsed
        except Exception as e:
            return False, f"测试模型失败: {str(e)}", 0

class LocalAgent:
    def __init__(self, config_path=".config.json", hooks_path=".hooks.json"):
        self.config = ConfigManager(config_path)
        self.hooks_manager = HooksManager(hooks_path)
        self.current_directory = self.config.config.get("paths", {}).get("working_directory", os.getcwd())
        os.chdir(self.current_directory)
        self.model_checker = ModelChecker()
        self.thinking_animation = ThinkingAnimation()
        
        # 创建备份文件夹（隐藏）
        self.backup_folder = self.config.config["file_operations"].get("backup_folder", ".Backup")
        self.backup_path = os.path.join(self.current_directory, self.backup_folder)
        self.hide_backup = self.config.config["file_operations"].get("hide_backup_folder", True)
        
        # 创建备份文件夹并设置为隐藏
        os.makedirs(self.backup_path, exist_ok=True)
        if self.hide_backup and sys.platform == "win32":
            hide_file_or_folder(self.backup_path)
        
        # 加载系统提示词
        self.system_prompt = self.load_system_prompt()
    
    def load_system_prompt(self) -> str:
        """加载系统提示词"""
        prompt_path = Path("prompts/system_prompt.txt")
        if prompt_path.exists():
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            return self.get_default_prompt()
    
    def get_default_prompt(self) -> str:
        """获取默认提示词"""
        return """你是一个文件系统助手Agent。请以JSON格式返回操作指令。

操作类型: 
- read_file: 读取文件
- create_file: 创建文件
- create_directory: 创建文件夹
- modify_file: 修改文件
- delete_file: 删除文件
- delete_directory: 删除文件夹
- list_directory: 列出目录内容
- execute_command: 执行PowerShell命令

示例:
用户: "列出当前目录"
回复: {"action": "list_directory", "params": {"path": "."}, "needs_confirmation": false}

用户: "读取config.json"
回复: {"action": "read_file", "params": {"path": "config.json"}, "needs_confirmation": false}

用户: "创建a.txt文件，内容是123"
回复: {"action": "create_file", "params": {"path": "a.txt", "content": "123"}, "needs_confirmation": false}

用户: "创建一个admin文件夹"
回复: {"action": "create_directory", "params": {"path": "admin"}, "needs_confirmation": false}

用户: "删除a.txt"
回复: {"action": "delete_file", "params": {"path": "a.txt"}, "needs_confirmation": true}

用户: "显示当前目录路径"
回复: {"action": "execute_command", "params": {"command": "Get-Location"}, "needs_confirmation": true}

如果是普通对话，返回: {"action": "chat", "response": "你的回复"}
"""
    
    def confirm_action(self, prompt: str) -> bool:
        """简化的确认对话框"""
        print(f"\n{YELLOW}{prompt}{RESET}")
        print(f"{CYAN}请输入 yes 或 no (y/n): {RESET}", end='', flush=True)
        
        try:
            choice = input().strip().lower()
            return choice in ['yes', 'y']
        except:
            return False
    
    def create_backup_with_timestamp(self, filepath: str) -> Optional[str]:
        """创建带时间戳的备份文件"""
        try:
            full_path = os.path.join(self.current_directory, filepath)
            if not os.path.exists(full_path):
                return None
            
            file_name = os.path.basename(filepath)
            file_base, file_ext = os.path.splitext(file_name)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{file_base}_{timestamp}{file_ext}.backup"
            backup_full_path = os.path.join(self.backup_path, backup_name)
            
            shutil.copy2(full_path, backup_full_path)
            
            if self.hide_backup and sys.platform == "win32":
                hide_file_or_folder(backup_full_path)
            
            return backup_name
        except Exception as e:
            print(f"{RED}创建备份失败: {str(e)}{RESET}")
            return None
    
    def run_hooks_tasks(self):
        """执行hooks中定义的自动任务"""
        if not self.hooks_manager.is_enabled():
            return
        
        auto_tasks = self.hooks_manager.get_auto_tasks()
        if not auto_tasks:
            return
        
        print(f"\n{CYAN}{'='*60}{RESET}")
        print(f"{CYAN}📋 执行自动任务{RESET}")
        print(f"{CYAN}{'='*60}{RESET}")
        
        custom_instructions = self.hooks_manager.get_custom_instructions()
        if custom_instructions:
            print(f"{CYAN}💡 {custom_instructions}{RESET}\n")
        
        for i, task in enumerate(auto_tasks, 1):
            print(f"\n{CYAN}📌 任务 {i}/{len(auto_tasks)}: {task}{RESET}")
            
            show_animation = self.config.config["ui"].get("show_thinking_animation", True)
            if show_animation:
                self.thinking_animation.start()
            
            full_prompt = task
            if custom_instructions:
                full_prompt = f"{custom_instructions}\n\n任务: {task}"
            
            llm_response, thinking_time = self.call_ollama(full_prompt)
            
            if show_animation:
                anim_time = self.thinking_animation.stop()
                total_thinking = max(thinking_time, anim_time)
            else:
                total_thinking = thinking_time
            
            if self.config.config["ui"].get("show_timings", True):
                print(f"{CYAN}⏱️ 思考时间: {total_thinking:.2f}秒{RESET}")
            
            action_data = self.parse_action(llm_response)
            result = self.execute_action(action_data)
            
            if result:
                print(f"\n{WHITE}{'─'*60}{RESET}")
                print(result)
                print(f"{WHITE}{'─'*60}{RESET}")
            
            if i < len(auto_tasks):
                time.sleep(1)
        
        print(f"\n{CYAN}{'='*60}{RESET}")
        print(f"{GREEN}✅ 所有任务执行完成{RESET}")
        print(f"{CYAN}{'='*60}{RESET}\n")
    
    def run_self_check(self, silent=False) -> bool:
        """运行自检程序"""
        if not silent:
            print(f"\n{CYAN}{'='*60}{RESET}")
            print(f"{CYAN}🔍 运行系统自检...{RESET}")
            print(f"{CYAN}{'='*60}{RESET}")
        
        all_passed = True
        
        if not silent:
            print(f"\n📌 1. 检查Python环境...")
        python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        if not silent:
            print(f"   Python版本: {python_version}")
        if sys.version_info.major >= 3 and sys.version_info.minor >= 7:
            if not silent:
                print(f"   {GREEN}✓ Python版本符合要求{RESET}")
        else:
            if not silent:
                print(f"   {RED}✗ Python版本过低{RESET}")
            all_passed = False
        
        if not silent:
            print(f"\n📌 2. 检查依赖包...")
        dependencies = ["requests", "colorama"]
        for dep in dependencies:
            try:
                __import__(dep)
                if not silent:
                    print(f"   {GREEN}✓ {dep} 已安装{RESET}")
            except ImportError:
                if not silent:
                    print(f"   {RED}✗ {dep} 未安装{RESET}")
                all_passed = False
        
        if not silent:
            print(f"\n📌 3. 检查Ollama服务...")
        service_ok, service_msg = self.model_checker.check_ollama_service(
            self.config.config["ollama"]["base_url"]
        )
        if service_ok:
            if not silent:
                print(f"   {GREEN}✓ {service_msg}{RESET}")
        else:
            if not silent:
                print(f"   {RED}✗ {service_msg}{RESET}")
            all_passed = False
        
        if service_ok:
            if not silent:
                print(f"\n📌 4. 检查模型: {self.config.get_model_name()}...")
            model_ok, model_msg = self.model_checker.check_model_available(
                self.config.get_model_name(),
                self.config.config["ollama"]["base_url"]
            )
            if model_ok:
                if not silent:
                    print(f"   {GREEN}✓ {model_msg}{RESET}")
                
                if not silent:
                    print(f"\n📌 5. 测试模型响应...")
                test_ok, test_msg, duration = self.model_checker.test_model_response(
                    self.config.get_model_name(),
                    self.config.config["ollama"]["base_url"]
                )
                if test_ok:
                    if not silent:
                        print(f"   {GREEN}✓ {test_msg}{RESET}")
                else:
                    if not silent:
                        print(f"   {RED}✗ {test_msg}{RESET}")
                    all_passed = False
            else:
                if not silent:
                    print(f"   {RED}✗ {model_msg}{RESET}")
                all_passed = False
        
        if not silent:
            print(f"\n📌 6. 检查配置文件...")
        if os.path.exists(".config.json"):
            if not silent:
                print(f"   {GREEN}✓ .config.json 存在{RESET}")
        else:
            if not silent:
                print(f"   {RED}✗ .config.json 不存在{RESET}")
            all_passed = False
        
        if not silent:
            print(f"\n📌 7. 检查hooks配置文件...")
        if os.path.exists(".hooks.json"):
            if not silent:
                print(f"   {GREEN}✓ .hooks.json 存在{RESET}")
                hooks_enabled = self.hooks_manager.is_enabled()
                if hooks_enabled:
                    task_count = len(self.hooks_manager.get_auto_tasks())
                    if not silent:
                        print(f"   {GREEN}   Hooks已启用，包含 {task_count} 个任务{RESET}")
                else:
                    if not silent:
                        print(f"   {YELLOW}   Hooks已禁用（enabled: false）{RESET}")
        else:
            if not silent:
                print(f"   {YELLOW}⚠️ .hooks.json 不存在（可选文件）{RESET}")
        
        if not silent:
            print(f"\n📌 8. 检查工作目录...")
        if os.path.exists(self.current_directory):
            if not silent:
                print(f"   {GREEN}✓ 工作目录: {self.current_directory}{RESET}")
        else:
            if not silent:
                print(f"   {RED}✗ 工作目录不存在{RESET}")
            all_passed = False
        
        if not silent:
            print(f"\n📌 9. 检查备份文件夹...")
        if os.path.exists(self.backup_path):
            if not silent:
                hidden_status = "(隐藏)" if self.hide_backup else ""
                print(f"   {GREEN}✓ 备份文件夹: {self.backup_folder} {hidden_status}{RESET}")
        else:
            os.makedirs(self.backup_path, exist_ok=True)
            if self.hide_backup and sys.platform == "win32":
                hide_file_or_folder(self.backup_path)
            if not silent:
                print(f"   {GREEN}✓ 已创建备份文件夹: {self.backup_folder}{RESET}")
        
        if not silent:
            print(f"\n{CYAN}{'='*60}{RESET}")
            if all_passed:
                print(f"{GREEN}✅ 所有检查通过！系统准备就绪{RESET}")
            else:
                print(f"{RED}❌ 部分检查未通过{RESET}")
            print(f"{CYAN}{'='*60}{RESET}\n")
        
        return all_passed
    
    def call_ollama(self, prompt: str) -> Tuple[str, float]:
        """调用本地Ollama模型"""
        ollama_config = self.config.config["ollama"]
        url = f"{ollama_config['base_url']}/api/generate"
        
        payload = {
            "model": self.config.get_model_name(),
            "prompt": prompt,
            "system": self.system_prompt,
            "stream": ollama_config["stream"],
            "options": {
                "temperature": self.config.config["model"]["temperature"],
                "top_p": self.config.config["model"]["top_p"],
                "top_k": self.config.config["model"]["top_k"],
                "num_predict": self.config.config["model"]["num_predict"],
                "repeat_penalty": self.config.config["model"]["repeat_penalty"]
            }
        }
        
        try:
            start_time = time.time()
            response = requests.post(url, json=payload, timeout=ollama_config["timeout"])
            response.raise_for_status()
            elapsed_time = time.time() - start_time
            
            result = response.json()
            return result.get("response", ""), elapsed_time
        except Exception as e:
            return f"Error: {str(e)}", 0
    
    def parse_action(self, llm_response: str) -> Dict[str, Any]:
        """解析LLM返回的操作指令"""
        try:
            json_start = llm_response.find('{')
            json_end = llm_response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                json_str = llm_response[json_start:json_end]
                return json.loads(json_str)
        except:
            pass
        return {"action": "chat", "response": llm_response}
    
    def is_safe_path(self, filepath: str) -> bool:
        """检查路径是否安全"""
        abs_path = os.path.abspath(os.path.join(self.current_directory, filepath))
        
        for blocked in self.config.config["security"]["blocked_paths"]:
            if abs_path.startswith(blocked):
                return False
        return True
    
    def execute_powershell_direct(self, command: str) -> str:
        """直接执行PowerShell命令（用于!前缀）"""
        try:
            start_time = time.time()
            print(f"{CYAN}⏳ 执行中...{RESET}")
            result = subprocess.run(
                ["powershell", "-Command", command],
                capture_output=True,
                text=True,
                shell=True,
                cwd=self.current_directory,
                timeout=self.config.config["agent"]["command_timeout"]
            )
            elapsed = time.time() - start_time
            
            output = ""
            if result.stdout:
                output += f"{GREEN}📤 输出:\n{result.stdout}{RESET}"
            if result.stderr:
                output += f"{RED}⚠️ 错误:\n{result.stderr}{RESET}"
            
            output += f"\n{CYAN}⏱️ 耗时: {elapsed:.2f}秒{RESET}"
            
            return output if output else f"{GREEN}✅ 执行完成 (无输出){RESET}"
        except subprocess.TimeoutExpired:
            return f"{RED}❌ 执行超时 (>{self.config.config['agent']['command_timeout']}秒){RESET}"
        except Exception as e:
            return f"{RED}❌ 执行失败: {str(e)}{RESET}"
    
    def read_file(self, filepath: str) -> str:
        """读取文件内容"""
        if not self.is_safe_path(filepath):
            return f"{RED}❌ 错误：访问被阻止的路径{RESET}"
        
        full_path = os.path.join(self.current_directory, filepath)
        try:
            if not os.path.exists(full_path):
                return f"{RED}❌ 文件不存在: {filepath}{RESET}"
            
            if os.path.isdir(full_path):
                return f"{RED}❌ 路径是文件夹，无法读取: {filepath}{RESET}"
            
            encoding = self.config.config["file_operations"]["default_encoding"]
            with open(full_path, 'r', encoding=encoding) as f:
                content = f.read()
                
                max_lines = self.config.config["agent"]["max_output_lines"]
                lines = content.split('\n')
                
                file_size = os.path.getsize(full_path)
                result = f"{CYAN}📄 文件: {filepath}{RESET}\n"
                result += f"{CYAN}📏 大小: {file_size} 字节{RESET}\n"
                result += f"{CYAN}📝 内容:{RESET}\n"
                result += f"{WHITE}{'─'*40}{RESET}\n"
                
                if len(lines) > max_lines:
                    content_display = '\n'.join(lines[:max_lines])
                    result += f"{GREEN}{content_display}{RESET}\n"
                    result += f"{YELLOW}... (内容已截断，共{len(lines)}行，显示前{max_lines}行){RESET}"
                else:
                    if content.strip():
                        result += f"{GREEN}{content}{RESET}"
                    else:
                        result += f"{YELLOW}(文件为空){RESET}"
                
                return result
        except Exception as e:
            return f"{RED}❌ 读取失败: {str(e)}{RESET}"
    
    def create_file(self, filepath: str, content: str = "") -> str:
        """创建新文件"""
        if not self.is_safe_path(filepath):
            return f"{RED}❌ 错误：访问被阻止的路径{RESET}"
        
        full_path = os.path.join(self.current_directory, filepath)
        
        dir_path = os.path.dirname(full_path)
        if dir_path and not os.path.exists(dir_path):
            try:
                os.makedirs(dir_path, exist_ok=True)
                print(f"{CYAN}📁 已创建父文件夹: {os.path.basename(dir_path)}{RESET}")
            except Exception as e:
                return f"{RED}❌ 创建父文件夹失败: {str(e)}{RESET}"
        
        try:
            if os.path.exists(full_path):
                if os.path.isdir(full_path):
                    return f"{YELLOW}⚠️ 路径已存在且是文件夹，无法创建同名文件: {filepath}{RESET}"
                else:
                    return f"{YELLOW}⚠️ 文件已存在: {filepath}\n💡 提示: 如需修改内容，请使用\"写入\"或\"修改\"词语{RESET}"
            
            encoding = self.config.config["file_operations"]["default_encoding"]
            with open(full_path, 'w', encoding=encoding) as f:
                f.write(content)
            
            return f"{GREEN}✅ 创建成功: {filepath}{RESET}"
        except Exception as e:
            return f"{RED}❌ 创建失败: {str(e)}{RESET}"
    
    def create_directory(self, dirpath: str) -> str:
        """创建新文件夹"""
        if not self.is_safe_path(dirpath):
            return f"{RED}❌ 错误：访问被阻止的路径{RESET}"
        
        full_path = os.path.join(self.current_directory, dirpath)
        try:
            if os.path.exists(full_path):
                if os.path.isfile(full_path):
                    return f"{YELLOW}⚠️ 路径已存在且是文件，无法创建同名文件夹: {dirpath}{RESET}"
                else:
                    return f"{YELLOW}⚠️ 文件夹已存在: {dirpath}{RESET}"
            
            os.makedirs(full_path, exist_ok=False)
            return f"{GREEN}✅ 创建成功: {dirpath}/ (文件夹){RESET}"
        except Exception as e:
            return f"{RED}❌ 创建文件夹失败: {str(e)}{RESET}"
    
    def modify_file(self, filepath: str, content: str) -> str:
        """修改现有文件内容"""
        if not self.is_safe_path(filepath):
            return f"{RED}❌ 错误：访问被阻止的路径{RESET}"
        
        full_path = os.path.join(self.current_directory, filepath)
        try:
            if not os.path.exists(full_path):
                return f"{RED}❌ 文件不存在: {filepath}\n💡 提示: 如需创建新文件，请使用\"创建\"词语{RESET}"
            
            if os.path.isdir(full_path):
                return f"{RED}❌ 路径是文件夹，无法作为文件修改: {filepath}{RESET}"
            
            with open(full_path, 'r', encoding='utf-8') as f:
                old_content = f.read()
            
            if self.config.config["file_operations"]["show_file_preview"]:
                print(f"\n{CYAN}📝 文件修改预览:{RESET}")
                print(f"{YELLOW}文件: {filepath}{RESET}")
                print(f"{CYAN}修改前内容:{RESET}")
                preview_lines = self.config.config["file_operations"]["preview_lines"]
                old_preview = '\n'.join(old_content.split('\n')[:preview_lines])
                print(f"{WHITE}{old_preview}{RESET}")
                if len(old_content.split('\n')) > preview_lines:
                    print(f"{YELLOW}... (共{len(old_content.split('\n'))}行){RESET}")
                
                print(f"\n{CYAN}修改后内容:{RESET}")
                new_preview = '\n'.join(content.split('\n')[:preview_lines])
                print(f"{WHITE}{new_preview}{RESET}")
                if len(content.split('\n')) > preview_lines:
                    print(f"{YELLOW}... (共{len(content.split('\n'))}行){RESET}")
            
            if self.config.config["file_operations"]["create_backup"]:
                backup_name = self.create_backup_with_timestamp(filepath)
                if backup_name:
                    print(f"{CYAN}📦 已创建备份: {self.backup_folder}/{backup_name}{RESET}")
            
            if not self.confirm_action("确认修改文件?"):
                return f"{YELLOW}操作已取消{RESET}"
            
            encoding = self.config.config["file_operations"]["default_encoding"]
            with open(full_path, 'w', encoding=encoding) as f:
                f.write(content)
            
            return f"{GREEN}✅ 修改成功: {filepath}{RESET}"
        except Exception as e:
            return f"{RED}❌ 修改失败: {str(e)}{RESET}"
    
    def delete_file(self, filepath: str, reason: str = "") -> str:
        """删除文件"""
        if not self.is_safe_path(filepath):
            return f"{RED}❌ 错误：访问被阻止的路径{RESET}"
        
        full_path = os.path.join(self.current_directory, filepath)
        try:
            if not os.path.exists(full_path):
                return f"{RED}❌ 文件不存在: {filepath}{RESET}"
            
            if os.path.isdir(full_path):
                return f"{RED}❌ 路径是文件夹，请使用删除文件夹命令: {filepath}{RESET}"
            
            file_size = os.path.getsize(full_path)
            file_mtime = datetime.fromtimestamp(os.path.getmtime(full_path))
            file_ctime = datetime.fromtimestamp(os.path.getctime(full_path))
            
            print(f"\n{RED}{'='*60}{RESET}")
            print(f"{RED}🗑️  删除操作预览{RESET}")
            print(f"{RED}{'='*60}{RESET}")
            print(f"{YELLOW}📄 文件: {filepath}{RESET}")
            print(f"{YELLOW}📏 大小: {file_size} 字节 ({file_size/1024:.2f} KB){RESET}")
            print(f"{YELLOW}📅 创建时间: {file_ctime.strftime('%Y-%m-%d %H:%M:%S')}{RESET}")
            print(f"{YELLOW}🕒 修改时间: {file_mtime.strftime('%Y-%m-%d %H:%M:%S')}{RESET}")
            
            ext = filepath.split('.')[-1].lower() if '.' in filepath else ''
            text_extensions = ['txt', 'py', 'json', 'md', 'csv', 'xml', 'yaml', 'yml', 'bat', 'ps1']
            if ext in text_extensions:
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        preview_lines = self.config.config["file_operations"]["preview_lines"]
                        lines = content.split('\n')
                        if lines:
                            print(f"\n{CYAN}📝 文件内容预览:{RESET}")
                            preview = '\n'.join(lines[:preview_lines])
                            print(f"{WHITE}{preview}{RESET}")
                            if len(lines) > preview_lines:
                                print(f"{YELLOW}... (共{len(lines)}行，显示前{preview_lines}行){RESET}")
                except:
                    pass
            
            if reason:
                print(f"\n{CYAN}💡 删除原因: {reason}{RESET}")
            
            print(f"\n{RED}⚠️  此操作不可恢复！{RESET}")
            
            if self.config.config["file_operations"]["create_backup"]:
                backup_name = self.create_backup_with_timestamp(filepath)
                if backup_name:
                    print(f"{CYAN}📦 已创建备份: {self.backup_folder}/{backup_name}{RESET}")
            
            print(f"\n{RED}{'='*60}{RESET}")
            if not self.confirm_action("⚠️  确认删除文件?"):
                return f"{YELLOW}操作已取消，文件已保留{RESET}"
            
            os.remove(full_path)
            
            print(f"\n{GREEN}✅ 文件已成功删除: {filepath}{RESET}")
            return f"{GREEN}删除操作完成{RESET}"
            
        except Exception as e:
            return f"{RED}❌ 删除失败: {str(e)}{RESET}"
    
    def delete_directory(self, dirpath: str, reason: str = "") -> str:
        """删除文件夹"""
        if not self.is_safe_path(dirpath):
            return f"{RED}❌ 错误：访问被阻止的路径{RESET}"
        
        full_path = os.path.join(self.current_directory, dirpath)
        try:
            if not os.path.exists(full_path):
                return f"{RED}❌ 文件夹不存在: {dirpath}{RESET}"
            
            if not os.path.isdir(full_path):
                return f"{RED}❌ 路径不是文件夹: {dirpath}{RESET}"
            
            total_size = 0
            file_count = 0
            for root, dirs, files in os.walk(full_path):
                for f in files:
                    file_path = os.path.join(root, f)
                    total_size += os.path.getsize(file_path)
                    file_count += 1
            
            print(f"\n{RED}{'='*60}{RESET}")
            print(f"{RED}🗑️  删除文件夹预览{RESET}")
            print(f"{RED}{'='*60}{RESET}")
            print(f"{YELLOW}📁 文件夹: {dirpath}{RESET}")
            print(f"{YELLOW}📏 大小: {total_size} 字节 ({total_size/1024:.2f} KB){RESET}")
            print(f"{YELLOW}📄 包含文件数: {file_count}{RESET}")
            
            if reason:
                print(f"\n{CYAN}💡 删除原因: {reason}{RESET}")
            
            print(f"\n{RED}⚠️  此操作不可恢复！将删除整个文件夹及其所有内容！{RESET}")
            
            print(f"\n{RED}{'='*60}{RESET}")
            if not self.confirm_action("⚠️  确认删除文件夹?"):
                return f"{YELLOW}操作已取消，文件夹已保留{RESET}"
            
            shutil.rmtree(full_path)
            
            print(f"\n{GREEN}✅ 文件夹已成功删除: {dirpath}{RESET}")
            return f"{GREEN}删除操作完成{RESET}"
            
        except Exception as e:
            return f"{RED}❌ 删除文件夹失败: {str(e)}{RESET}"
    
    def list_directory(self, path: str = ".") -> str:
        """列出目录内容"""
        full_path = os.path.join(self.current_directory, path)
        try:
            items = os.listdir(full_path)
            
            dirs = []
            files = []
            py_files = []
            json_files = []
            
            for item in items:
                item_path = os.path.join(full_path, item)
                if os.path.isdir(item_path):
                    is_hidden = False
                    if sys.platform == "win32":
                        try:
                            attrs = ctypes.windll.kernel32.GetFileAttributesW(item_path)
                            is_hidden = (attrs & 2) != 0
                        except:
                            pass
                    dirs.append((item, is_hidden))
                else:
                    files.append(item)
                    if item.endswith('.py'):
                        py_files.append(item)
                    elif item.endswith('.json'):
                        json_files.append(item)
            
            result = f"{CYAN}📂 当前目录: {self.current_directory}{RESET}\n\n"
            
            if dirs:
                result += f"{MAGENTA}📁 文件夹 ({len(dirs)}):{RESET}\n"
                for d, is_hidden in sorted(dirs):
                    if is_hidden:
                        result += f"  📁 {d}/ (隐藏)\n"
                    else:
                        result += f"  📁 {d}/\n"
                result += "\n"
            
            if files:
                result += f"{MAGENTA}📄 文件 ({len(files)}):{RESET}\n"
                for f in sorted(files):
                    file_path = os.path.join(full_path, f)
                    size = os.path.getsize(file_path)
                    if size < 1024:
                        size_str = f"{size}B"
                    elif size < 1024 * 1024:
                        size_str = f"{size/1024:.1f}KB"
                    else:
                        size_str = f"{size/(1024*1024):.1f}MB"
                    result += f"  📄 {f} ({size_str})\n"
            
            if py_files:
                result += f"\n{CYAN}🐍 Python文件 ({len(py_files)}):{RESET}\n"
                for f in py_files:
                    result += f"  • {f}\n"
            
            if json_files:
                result += f"\n{CYAN}📋 JSON文件 ({len(json_files)}):{RESET}\n"
                for f in json_files:
                    result += f"  • {f}\n"
            
            return result
        except Exception as e:
            return f"{RED}❌ 列出失败: {str(e)}{RESET}"
    
    def execute_command(self, command: str, reason: str = "") -> str:
        """执行PowerShell命令"""
        max_length = self.config.config["security"]["max_command_length"]
        if len(command) > max_length:
            return f"{RED}❌ 命令过长 ({len(command)} > {max_length}){RESET}"
        
        print(f"\n{YELLOW}{'='*60}{RESET}")
        print(f"{YELLOW}💻 PowerShell 命令预览{RESET}")
        print(f"{YELLOW}{'='*60}{RESET}")
        print(f"{CYAN}命令: {WHITE}{command}{RESET}")
        
        if reason:
            print(f"{CYAN}原因: {WHITE}{reason}{RESET}")
        
        print(f"{YELLOW}{'='*60}{RESET}")
        
        if not self.confirm_action("确认执行命令?"):
            return f"{YELLOW}操作已取消{RESET}"
        
        try:
            start_time = time.time()
            print(f"{CYAN}⏳ 执行中...{RESET}")
            result = subprocess.run(
                ["powershell", "-Command", command],
                capture_output=True,
                text=True,
                shell=True,
                cwd=self.current_directory,
                timeout=self.config.config["agent"]["command_timeout"]
            )
            elapsed = time.time() - start_time
            
            output = ""
            if result.stdout:
                output += f"{GREEN}📤 输出:\n{result.stdout}{RESET}\n"
            if result.stderr:
                output += f"{RED}⚠️ 错误:\n{result.stderr}{RESET}\n"
            
            output += f"{CYAN}⏱️ 耗时: {elapsed:.2f}秒{RESET}"
            
            return output if output else f"{GREEN}✅ 执行完成 (无输出){RESET}"
        except subprocess.TimeoutExpired:
            return f"{RED}❌ 执行超时 (>{self.config.config['agent']['command_timeout']}秒){RESET}"
        except Exception as e:
            return f"{RED}❌ 执行失败: {str(e)}{RESET}"
    
    def execute_action(self, action_data: Dict[str, Any]) -> str:
        """执行解析后的操作，带权限检查"""
        action = action_data.get("action")
        params = action_data.get("params", {})
        reason = action_data.get("reason", action_data.get("reasoning", ""))
        
        # 获取安全配置
        security_config = self.config.config.get("security", {})
        allow_file_deletion = security_config.get("allow_file_deletion", False)
        allow_file_modification = security_config.get("allow_file_modification", False)
        allow_file_creation = security_config.get("allow_file_creation", False)
        allow_folder_deletion = security_config.get("allow_folder_deletion", False)
        allow_folder_creation = security_config.get("allow_folder_creation", False)
        
        # 只读操作 - 始终允许
        if action == "read_file":
            return self.read_file(params.get("path", ""))
        elif action == "list_directory":
            return self.list_directory(params.get("path", "."))
        elif action == "execute_command":
            return self.execute_command(params.get("command", ""), reason)
        elif action == "chat":
            return action_data.get("response", "无法理解您的请求")
        
        # 创建文件 - 需要开关开启
        elif action == "create_file":
            if not allow_file_creation:
                return f"{YELLOW}⚠️ 文件创建功能已禁用。请在 .config.json 中设置 allow_file_creation: true 以启用{RESET}"
            return self.create_file(params.get("path", ""), params.get("content", ""))
        
        # 创建文件夹 - 需要开关开启
        elif action == "create_directory":
            if not allow_folder_creation:
                return f"{YELLOW}⚠️ 文件夹创建功能已禁用。请在 .config.json 中设置 allow_folder_creation: true 以启用{RESET}"
            return self.create_directory(params.get("path", ""))
        
        # 修改文件 - 需要开关开启
        elif action == "modify_file":
            if not allow_file_modification:
                return f"{YELLOW}⚠️ 文件修改功能已禁用。请在 .config.json 中设置 allow_file_modification: true 以启用{RESET}"
            return self.modify_file(params.get("path", ""), params.get("content", ""))
        
        # 删除文件 - 需要开关开启
        elif action == "delete_file":
            if not allow_file_deletion:
                return f"{YELLOW}⚠️ 文件删除功能已禁用。请在 .config.json 中设置 allow_file_deletion: true 以启用{RESET}"
            return self.delete_file(params.get("path", ""), reason)
        
        # 删除文件夹 - 需要开关开启
        elif action == "delete_directory":
            if not allow_folder_deletion:
                return f"{YELLOW}⚠️ 文件夹删除功能已禁用。请在 .config.json 中设置 allow_folder_deletion: true 以启用{RESET}"
            return self.delete_directory(params.get("path", ""), reason)
        
        else:
            return f"{RED}未知操作: {action}{RESET}"
    
    def print_banner(self):
        """打印启动横幅，包含权限状态"""
        if not self.config.config["ui"]["banner_enabled"]:
            return
        
        model_name = self.config.get_model_name()
        security_config = self.config.config.get("security", {})
        
        # 权限状态
        can_create = security_config.get("allow_file_creation", False)
        can_modify = security_config.get("allow_file_modification", False)
        can_delete = security_config.get("allow_file_deletion", False)
        can_create_folder = security_config.get("allow_folder_creation", False)
        can_delete_folder = security_config.get("allow_folder_deletion", False)
        
        status_color = GREEN if (can_create or can_modify or can_delete) else YELLOW
        status_text = "读写模式" if (can_create or can_modify or can_delete) else "只读模式"
        
        banner = f"""
{CYAN}╔════════════════════════════════════════════════════════════╗
║              🤖 本地AI Agent 已启动                         ║
╠════════════════════════════════════════════════════════════╣
║  当前模型: {model_name:<48}║
║  工作目录: {self.current_directory[:45]:<45}║
║  备份目录: {self.backup_folder} (隐藏){' ' * (38 - len(self.backup_folder))}║
╠════════════════════════════════════════════════════════════╣
║  权限状态: {status_color}{status_text:<46}{RESET}║
║  ├─ 创建文件: {'✅' if can_create else '❌'}{' ' * 47}║
║  ├─ 修改文件: {'✅' if can_modify else '❌'}{' ' * 47}║
║  ├─ 删除文件: {'✅' if can_delete else '❌'}{' ' * 47}║
║  ├─ 创建文件夹: {'✅' if can_create_folder else '❌'}{' ' * 46}║
║  └─ 删除文件夹: {'✅' if can_delete_folder else '❌'}{' ' * 46}║
╠════════════════════════════════════════════════════════════╣
║  支持操作:                                                  ║
║  • 读取/查看文件 - 始终允许                                ║
║  • 创建/修改/删除 - 需要开启对应权限                       ║
║  • 执行PowerShell命令 - 需要确认                           ║
╠════════════════════════════════════════════════════════════╣
║  命令规则:                                                  ║
║  • !命令     - 直接执行PowerShell命令                      ║
║  • /exit     - 退出程序                                    ║
║  • /selfcheck- 运行自检                                    ║
║  • /hooks    - 重新执行任务                                ║
╠════════════════════════════════════════════════════════════╣
║  💡 提示:                                                   ║
║  • 当前为{'只读模式，编辑 .config.json 开启写入权限' if not (can_create or can_modify or can_delete) else '读写模式，请谨慎操作'}{' ' * (36 - len('只读模式，编辑 .config.json 开启写入权限' if not (can_create or can_modify or can_delete) else '读写模式，请谨慎操作'))}║
║  • 修改模型: 编辑 .config.json 中的 model.name             ║
║  • 切换到7B模型可提高理解准确度                            ║
╚════════════════════════════════════════════════════════════╝{RESET}
"""
        print(banner)
    
    def run(self):
        """主循环"""
        self.print_banner()
        
        if self.config.config["agent"]["auto_check_model"]:
            self.run_self_check()
        
        if self.hooks_manager.is_enabled() and self.hooks_manager.run_on_startup():
            if self.hooks_manager.tasks_before_prompt():
                self.run_hooks_tasks()
        
        # 获取权限状态
        security_config = self.config.config.get("security", {})
        is_readonly = not any([
            security_config.get("allow_file_creation", False),
            security_config.get("allow_file_modification", False),
            security_config.get("allow_file_deletion", False),
            security_config.get("allow_folder_creation", False),
            security_config.get("allow_folder_deletion", False)
        ])
        
        if is_readonly:
            print(f"{GREEN}✅ Agent就绪，当前为只读模式{RESET}")
            print(f"{CYAN}💡 提示: {RESET}")
            print(f"   {CYAN}• 可以查看、读取、列出所有文件{RESET}")
            print(f"   {CYAN}• 创建/修改/删除操作已被禁用{RESET}")
            print(f"   {CYAN}• 如需启用写入权限，编辑 .config.json 设置对应开关为 true{RESET}")
            print(f"   {CYAN}• 输入 '!<命令>' 直接执行PowerShell命令（会绕过限制）{RESET}\n")
        else:
            print(f"{GREEN}✅ Agent就绪，读写模式已启用{RESET}")
            print(f"{CYAN}💡 提示: {RESET}")
            print(f"   {CYAN}• 输入 '!<命令>' 直接执行PowerShell命令{RESET}")
            print(f"   {CYAN}• 输入自然语言让AI理解和执行{RESET}")
            print(f"   {CYAN}• 输入 '/exit' 退出程序{RESET}\n")
        
        while True:
            try:
                prompt_symbol = self.config.config["ui"]["prompt_symbol"]
                print(f"{GREEN}{self.current_directory}{RESET}{WHITE}{prompt_symbol}{RESET} ", end='', flush=True)
                user_input = input().strip()
                
                if user_input.startswith('!'):
                    command = user_input[1:].strip()
                    if command:
                        print(f"{CYAN}🔧 直接执行PowerShell命令...{RESET}")
                        result = self.execute_powershell_direct(command)
                        print(f"\n{WHITE}{'─'*60}{RESET}")
                        print(result)
                        print(f"{WHITE}{'─'*60}{RESET}\n")
                    else:
                        print(f"{YELLOW}请提供要执行的命令{RESET}")
                    continue
                
                if user_input.lower() in ['/exit', '/quit', 'exit', 'quit']:
                    print(f"{GREEN}👋 再见！{RESET}")
                    break
                
                if user_input.lower() == '/selfcheck':
                    self.run_self_check()
                    continue
                
                if user_input.lower() == '/hooks':
                    self.hooks_manager = HooksManager(".hooks.json")
                    if self.hooks_manager.is_enabled():
                        self.run_hooks_tasks()
                    else:
                        print(f"{YELLOW}.hooks.json 未启用或不存在{RESET}")
                    continue
                
                if user_input.lower() == '/help':
                    print(f"\n{CYAN}可用命令:{RESET}")
                    print(f"  !<命令>            - 直接执行PowerShell命令")
                    print(f"  /selfcheck         - 运行系统自检")
                    print(f"  /hooks             - 重新执行任务")
                    print(f"  /exit              - 退出程序")
                    print(f"  /help              - 显示此帮助")
                    print(f"\n{CYAN}使用示例:{RESET}")
                    print(f"  • 列出当前目录")
                    print(f"  • 读取.config.json")
                    print(f"  • 创建一个test.txt文件")
                    print(f"  • 删除test.txt")
                    print(f"\n{CYAN}权限说明:{RESET}")
                    print(f"  只读模式: 只能查看和分析")
                    print(f"  读写模式: 可以创建/修改/删除文件")
                    print(f"  修改 .config.json 中的 security 部分可调整权限\n")
                    continue
                
                if not user_input:
                    continue
                
                show_animation = self.config.config["ui"].get("show_thinking_animation", True)
                if show_animation:
                    self.thinking_animation.start()
                
                llm_response, thinking_time = self.call_ollama(user_input)
                
                if show_animation:
                    anim_time = self.thinking_animation.stop()
                    total_thinking = max(thinking_time, anim_time)
                else:
                    total_thinking = thinking_time
                
                if self.config.config["ui"].get("show_timings", True):
                    print(f"{CYAN}⏱️ 思考时间: {total_thinking:.2f}秒{RESET}")
                
                action_data = self.parse_action(llm_response)
                result = self.execute_action(action_data)
                
                if result:
                    print(f"\n{WHITE}{'─'*60}{RESET}")
                    print(result)
                    print(f"{WHITE}{'─'*60}{RESET}\n")
                
            except KeyboardInterrupt:
                print(f"\n{YELLOW}程序已中断，输入 /exit 退出{RESET}")
                continue
            except EOFError:
                print(f"\n{GREEN}再见！{RESET}")
                break
            except Exception as e:
                print(f"{RED}错误: {str(e)}{RESET}")

def main():
    try:
        agent = LocalAgent(".config.json", ".hooks.json")
        agent.run()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}程序已退出{RESET}")
    except Exception as e:
        print(f"{RED}致命错误: {str(e)}{RESET}")
        input("按回车键退出...")

if __name__ == "__main__":
    main()