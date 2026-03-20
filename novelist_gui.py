import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import re
import json
import urllib.request
import urllib.error
from datetime import datetime

class LLMClient:
    def __init__(self, config):
        self.api_key = config.get("api_key", "")
        self.api_base = config.get("api_base", "").rstrip("/")
        self.model = config.get("model", "gpt-3.5-turbo")
    
    def chat(self, messages, temperature=0.7):
        if not self.api_base or not self.api_key:
            raise ValueError("请先配置 API 地址和密钥")
        
        url = f"{self.api_base}/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature
        }
        
        req = urllib.request.Request(
            url, 
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        try:
            print(f"发送请求到: {url}")
            print(f"请求数据: {json.dumps(data, ensure_ascii=False)[:500]}...")
            
            with urllib.request.urlopen(req, timeout=1200) as response:  # 增加超时时间到20分钟
                result = json.loads(response.read().decode('utf-8'))
                print(f"响应状态: {response.status}")
                print(f"响应数据: {json.dumps(result, ensure_ascii=False)[:500]}...")
                return result['choices'][0]['message']['content']
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            print(f"HTTP 错误: {e.code} - {error_body}")
            raise Exception(f"API 调用失败: {e.code} - {error_body}")
        except Exception as e:
            print(f"请求错误: {str(e)}")
            raise Exception(f"API 调用失败: {str(e)}")


class ChineseNovelistGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("中文小说创作助手")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        self.config_file = "novelist_config.json"
        self.history_file = "novelist_history.json"
        self.projects_dir = "projects"
        self.load_config()
        self.load_history()
        
        self.novel_info = {
            "题材": "",
            "主角设定": "",
            "主角职业": "",
            "主角性格": "",
            "核心冲突": "",
            "章节数量": "",
            "小说名称": "",
            "project_id": ""
        }
        
        self.llm_client = None
        self.update_llm_client()
        
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        self.tab0 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab0, text="模型配置")
        self.create_tab0()
        
        self.tab1 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab1, text="第一阶段：5问确认")
        self.create_tab1()
        
        self.tab2 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab2, text="第二阶段：规划")
        self.create_tab2()
        
        self.tab3 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab3, text="第三阶段：创作")
        self.create_tab3()
        
        self.tab4 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab4, text="工具")
        self.create_tab4()
    
    def load_config(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        else:
            self.config = {
                "api_base": "",
                "api_key": "",
                "model": "gpt-3.5-turbo"
            }
    
    def load_history(self):
        if os.path.exists(self.history_file):
            with open(self.history_file, "r", encoding="utf-8") as f:
                self.history = json.load(f)
        else:
            self.history = []
    
    def save_history(self, config):
        # 添加时间戳
        config_with_timestamp = config.copy()
        config_with_timestamp["timestamp"] = datetime.now().isoformat()
        
        # 检查是否存在相同小说名称的配置
        novel_name = config.get("小说名称", "")
        if novel_name:
            # 移除相同小说名称的历史记录
            self.history = [item for item in self.history if item.get("小说名称", "") != novel_name]
        
        # 添加到历史记录开头
        self.history.insert(0, config_with_timestamp)
        
        # 限制历史记录数量
        if len(self.history) > 20:
            self.history = self.history[:20]
        
        # 保存到文件
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def save_config(self):
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
        self.update_llm_client()
    
    def update_llm_client(self):
        if self.config.get("api_base") and self.config.get("api_key"):
            self.llm_client = LLMClient(self.config)
        else:
            self.llm_client = None
    
    def create_tab0(self):
        frame = ttk.Frame(self.tab0)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="OpenAI 兼容 API 配置", font=('微软雅黑', 14, 'bold')).pack(anchor=tk.W, pady=10)
        
        ttk.Label(frame, text="API 地址（OpenAI 兼容）：", font=('微软雅黑', 10)).pack(anchor=tk.W, pady=5)
        self.api_base_var = tk.StringVar(value=self.config.get("api_base", ""))
        api_base_entry = ttk.Entry(frame, textvariable=self.api_base_var, width=60)
        api_base_entry.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="API 密钥：", font=('微软雅黑', 10)).pack(anchor=tk.W, pady=5)
        self.api_key_var = tk.StringVar(value=self.config.get("api_key", ""))
        api_key_entry = ttk.Entry(frame, textvariable=self.api_key_var, width=60, show="*")
        api_key_entry.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="模型名称：", font=('微软雅黑', 10)).pack(anchor=tk.W, pady=5)
        self.model_var = tk.StringVar(value=self.config.get("model", "gpt-3.5-turbo"))
        model_entry = ttk.Entry(frame, textvariable=self.model_var, width=60)
        model_entry.pack(anchor=tk.W, pady=5)
        
        save_config_btn = ttk.Button(frame, text="保存配置", command=self.save_llm_config)
        save_config_btn.pack(anchor=tk.W, pady=10)
        
        test_config_btn = ttk.Button(frame, text="测试连接", command=self.test_llm_connection)
        test_config_btn.pack(anchor=tk.W, pady=5)
        
        self.test_result_label = ttk.Label(frame, text="", font=('微软雅黑', 10))
        self.test_result_label.pack(anchor=tk.W, pady=5)
        
        ttk.Separator(frame, orient='horizontal').pack(fill=tk.X, pady=20)
        
        ttk.Label(frame, text="常用 API 地址示例：", font=('微软雅黑', 11, 'bold')).pack(anchor=tk.W, pady=5)
        examples = [
            "OpenAI: https://api.openai.com/v1",
            "Azure OpenAI: https://your-resource.openai.azure.com",
            "Ollama (本地): http://localhost:11434/v1",
            "硅基流动: https://api.siliconflow.cn/v1",
            "其他兼容 API: 根据服务商提供"
        ]
        for ex in examples:
            ttk.Label(frame, text=f"• {ex}", font=('微软雅黑', 9)).pack(anchor=tk.W, pady=2)
    
    def save_llm_config(self):
        self.config["api_base"] = self.api_base_var.get().strip()
        self.config["api_key"] = self.api_key_var.get().strip()
        self.config["model"] = self.model_var.get().strip()
        self.save_config()
        messagebox.showinfo("成功", "配置已保存！")
    
    def test_llm_connection(self):
        if not self.llm_client:
            self.test_result_label.config(text="请先保存配置", foreground="red")
            return
        
        try:
            result = self.llm_client.chat(
                [{"role": "user", "content": "请回复'连接成功'。"}],
                temperature=0.7)
            self.test_result_label.config(text=f"连接成功！模型回复: {result[:50]}...", foreground="green")
        except Exception as e:
            self.test_result_label.config(text=f"连接失败: {str(e)}", foreground="red")
    
    def create_tab1(self):
        frame = ttk.Frame(self.tab1)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="问题1：你想要创作什么题材的小说？", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        genres = ["悬疑推理（侦探、破案、解谜）", "现代言情（都市、职场、恋爱）", "古代言情（宫廷、江湖、穿越）",
                 "奇幻玄幻（魔法、异世界、修真）", "科幻未来（科技、太空、末世）", "武侠仙侠（江湖、门派、飞升）",
                 "历史架空（朝堂、战争、权谋）", "都市现实（生活、成长、社会）"]
        self.genre_var = tk.StringVar()
        genre_combo = ttk.Combobox(frame, textvariable=self.genre_var, values=genres, width=50)
        genre_combo.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="问题2：主角是什么设定？", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        protagonist_types = ["男性主角（独角戏）", "女性主角（独角戏）", "双主角（男女双线）", "群像戏（多线叙事）"]
        self.protagonist_var = tk.StringVar()
        prot_combo = ttk.Combobox(frame, textvariable=self.protagonist_var, values=protagonist_types, width=50)
        prot_combo.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="主角职业/身份：", font=('微软雅黑', 10)).pack(anchor=tk.W, pady=5)
        self.profession_var = tk.StringVar()
        profession_entry = ttk.Entry(frame, textvariable=self.profession_var, width=50)
        profession_entry.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="问题3：主角的核心性格是？", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        personalities = ["热血正义（积极、勇敢、有担当）", "冷静智慧（理性、谋略、高智商）", "温暖治愈（善良、温柔、有同理心）",
                        "高冷孤傲（冷漠、独立、强大）", "阴暗腹黑（心机、算计、复仇）", "成长逆袭（从弱到强、打脸升级）"]
        self.personality_var = tk.StringVar()
        personality_combo = ttk.Combobox(frame, textvariable=self.personality_var, values=personalities, width=50)
        personality_combo.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="问题4：小说的核心冲突是什么？", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        conflicts = ["生死存亡（生存危机、逃出生天）", "查明真相（寻找答案、揭露秘密）", "爱情阻碍（追求真爱、克服阻碍）",
                    "复仇雪恨（复仇计划、伸张正义）", "权力争夺（竞争上位、资源争夺）", "成长突破（自我突破、实现价值）",
                    "守护保护（守护重要的人或事）"]
        self.conflict_var = tk.StringVar()
        conflict_combo = ttk.Combobox(frame, textvariable=self.conflict_var, values=conflicts, width=50)
        conflict_combo.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="问题5：你计划创作多少章？", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        chapters = ["10章（短篇，约3-5万字）", "15章（中短篇，约4.5-7.5万字）", "20章（中篇，约6-10万字）",
                   "30章（中长篇，约9-15万字）", "50章（长篇，约15-25万字）", "自定义（输入具体章节数）"]
        self.chapter_var = tk.StringVar()
        chapter_combo = ttk.Combobox(frame, textvariable=self.chapter_var, values=chapters, width=50)
        chapter_combo.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="自定义章节数：", font=('微软雅黑', 10)).pack(anchor=tk.W, pady=5)
        self.custom_chapters_var = tk.StringVar()
        custom_chapters_entry = ttk.Entry(frame, textvariable=self.custom_chapters_var, width=20)
        custom_chapters_entry.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="小说名称：", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        self.novel_name_var = tk.StringVar()
        novel_name_entry = ttk.Entry(frame, textvariable=self.novel_name_var, width=50)
        novel_name_entry.pack(anchor=tk.W, pady=5)
       # 保存按钮
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(anchor=tk.CENTER, pady=20)
        
        save_button = ttk.Button(btn_frame, text="保存选择", command=self.save_tab1)
        save_button.pack(side=tk.LEFT, padx=10)
        
        history_button = ttk.Button(btn_frame, text="历史配置", command=self.show_history)
        history_button.pack(side=tk.LEFT, padx=10)
    
    def show_history(self):
        """显示历史配置"""
        if not self.history:
            messagebox.showinfo("提示", "暂无历史配置")
            return
        
        # 创建历史配置窗口
        history_window = tk.Toplevel(self.root)
        history_window.title("历史配置")
        history_window.geometry("800x600")
        
        # 创建列表框
        listbox = tk.Listbox(history_window, width=100, height=20)
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 填充历史记录
        for i, item in enumerate(self.history):
            novel_name = item.get("小说名称", "未知")
            genre = item.get("题材", "未知")
            timestamp = item.get("timestamp", "未知")
            # 格式化时间
            try:
                dt = datetime.fromisoformat(timestamp)
                formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                formatted_time = timestamp
            
            display_text = f"[{formatted_time}] {novel_name} - {genre}"
            listbox.insert(tk.END, display_text)
        
        # 选择按钮
        def select_history():
            selected_index = listbox.curselection()
            if not selected_index:
                messagebox.showinfo("提示", "请选择一个历史配置")
                return
            
            index = selected_index[0]
            selected_config = self.history[index]
            
            # 填充到表单和 novel_info
            for key, value in selected_config.items():
                self.novel_info[key] = value
            
            # 填充表单控件
            if "题材" in selected_config:
                self.genre_var.set(selected_config["题材"])
            if "主角设定" in selected_config:
                self.protagonist_var.set(selected_config["主角设定"])
            if "主角职业" in selected_config:
                self.profession_var.set(selected_config["主角职业"])
            if "主角性格" in selected_config:
                self.personality_var.set(selected_config["主角性格"])
            if "核心冲突" in selected_config:
                self.conflict_var.set(selected_config["核心冲突"])
            if "章节数量" in selected_config:
                chapter_count = selected_config["章节数量"]
                # 检查是否是自定义
                if isinstance(chapter_count, str) and "自定义" not in chapter_count:
                    self.chapter_var.set(chapter_count)
                else:
                    self.chapter_var.set("自定义（输入具体章节数）")
                    if isinstance(chapter_count, str):
                        # 提取数字
                        match = re.search(r'\d+', chapter_count)
                        if match:
                            self.custom_chapters_var.set(match.group())
                    else:
                        self.custom_chapters_var.set(str(chapter_count))
            if "小说名称" in selected_config:
                self.novel_name_var.set(selected_config["小说名称"])
            if "project_id" in selected_config:
                self.novel_info["project_id"] = selected_config["project_id"]
            
            history_window.destroy()
            messagebox.showinfo("成功", "历史配置已加载")
        
        # 按钮框架
        button_frame = ttk.Frame(history_window)
        button_frame.pack(pady=10)
        
        select_button = ttk.Button(button_frame, text="选择", command=select_history)
        select_button.pack(side=tk.LEFT, padx=10)
        
        close_button = ttk.Button(button_frame, text="关闭", command=history_window.destroy)
        close_button.pack(side=tk.LEFT, padx=10)
    
    def save_tab1(self):
        try:
            if not self.genre_var.get():
                messagebox.showerror("错误", "请选择小说题材")
                return
            if not self.protagonist_var.get():
                messagebox.showerror("错误", "请选择主角设定")
                return
            if not self.personality_var.get():
                messagebox.showerror("错误", "请选择主角性格")
                return
            if not self.conflict_var.get():
                messagebox.showerror("错误", "请选择核心冲突")
                return
            if not self.chapter_var.get():
                messagebox.showerror("错误", "请选择章节数量")
                return
            if not self.novel_name_var.get():
                messagebox.showerror("错误", "请输入小说名称")
                return
            
            # 保存信息
            self.novel_info["题材"] = self.genre_var.get()
            self.novel_info["主角设定"] = self.protagonist_var.get()
            self.novel_info["主角职业"] = self.profession_var.get()
            self.novel_info["主角性格"] = self.personality_var.get()
            self.novel_info["核心冲突"] = self.conflict_var.get()
            
            if self.chapter_var.get() == "自定义（输入具体章节数）":
                if not self.custom_chapters_var.get():
                    messagebox.showerror("错误", "请输入自定义章节数")
                    return
                self.novel_info["章节数量"] = self.custom_chapters_var.get()
            else:
                self.novel_info["章节数量"] = self.chapter_var.get()
            
            self.novel_info["小说名称"] = self.novel_name_var.get()
            
            # 生成项目ID（日期+编号）
            if not self.novel_info.get("project_id"):
                timestamp = datetime.now().strftime("%Y%m%d")
                # 查找当天的项目数量
                if not os.path.exists(self.projects_dir):
                    os.makedirs(self.projects_dir)
                
                today_projects = [d for d in os.listdir(self.projects_dir) if d.startswith(timestamp)]
                project_num = len(today_projects) + 1
                project_id = f"{timestamp}_{project_num:03d}"
                self.novel_info["project_id"] = project_id
            
            # 创建或更新项目文件夹
            project_dir = os.path.join(self.projects_dir, self.novel_info["project_id"])
            if not os.path.exists(project_dir):
                os.makedirs(project_dir)
            
            # 保存项目配置
            config_path = os.path.join(project_dir, "config.json")
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(self.novel_info, f, ensure_ascii=False, indent=2)
            
            # 保存到历史记录
            self.save_history(self.novel_info.copy())
            
            messagebox.showinfo("成功", f"保存成功！项目文件夹：{project_dir}")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败：{str(e)}")
            print(f"保存错误: {str(e)}")
    
    def create_tab2(self):
        frame = ttk.Frame(self.tab2)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="已保存的小说信息：", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=10)
        
        self.info_text = tk.Text(frame, height=8, width=80)
        self.info_text.pack(anchor=tk.W, pady=5)
        
        refresh_button = ttk.Button(frame, text="刷新信息", command=self.refresh_info)
        refresh_button.pack(anchor=tk.W, pady=5)
        
        create_outline_button = ttk.Button(frame, text="AI 生成大纲", command=self.ai_create_outline)
        create_outline_button.pack(anchor=tk.W, pady=5)
        
        create_characters_button = ttk.Button(frame, text="AI 生成人物档案", command=self.ai_create_character_profile)
        create_characters_button.pack(anchor=tk.W, pady=5)
        
        view_outline_button = ttk.Button(frame, text="查看大纲", command=self.view_outline)
        view_outline_button.pack(anchor=tk.W, pady=5)
        
        view_characters_button = ttk.Button(frame, text="查看人物档案", command=self.view_character_profile)
        view_characters_button.pack(anchor=tk.W, pady=5)
        
        confirm_button = ttk.Button(frame, text="确认规划", command=self.confirm_plan)
        confirm_button.pack(anchor=tk.CENTER, pady=20)
    
    def refresh_info(self):
        self.info_text.delete(1.0, tk.END)
        for key, value in self.novel_info.items():
            self.info_text.insert(tk.END, f"{key}：{value}\n")
    
    def create_project_folder(self):
        if not self.novel_info["小说名称"]:
            messagebox.showerror("错误", "请先在第一阶段填写小说名称")
            return
        
        if not os.path.exists("novels"):
            os.makedirs("novels")
        
        novel_dir = os.path.join("novels", self.novel_info["小说名称"])
        if not os.path.exists(novel_dir):
            os.makedirs(novel_dir)
            messagebox.showinfo("成功", f"项目文件夹创建成功：{novel_dir}")
        else:
            messagebox.showinfo("提示", f"项目文件夹已存在：{novel_dir}")
    
    def view_outline(self):
        if not self.novel_info.get("project_id"):
            messagebox.showerror("错误", "请先在第一阶段保存项目")
            return
        
        project_dir = os.path.join(self.projects_dir, self.novel_info["project_id"])
        outline_path = os.path.join(project_dir, "00-大纲.md")
        
        if not os.path.exists(outline_path):
            messagebox.showerror("错误", "大纲文件不存在")
            return
        
        # 用记事本打开大纲文件
        os.system(f"notepad.exe {outline_path}")
    
    def view_character_profile(self):
        if not self.novel_info.get("project_id"):
            messagebox.showerror("错误", "请先在第一阶段保存项目")
            return
        
        project_dir = os.path.join(self.projects_dir, self.novel_info["project_id"])
        character_path = os.path.join(project_dir, "01-人物档案.md")
        
        if not os.path.exists(character_path):
            messagebox.showerror("错误", "人物档案文件不存在")
            return
        
        # 用记事本打开人物档案文件
        os.system(f"notepad.exe {character_path}")
    
    def ai_create_outline(self):
        try:
            if not self.llm_client:
                messagebox.showerror("错误", "请先在'模型配置'页面配置 API 并保存")
                return
            
            if not self.novel_info.get("project_id"):
                messagebox.showerror("错误", "请先在第一阶段保存项目")
                return
            
            # 读取项目配置
            project_dir = os.path.join(self.projects_dir, self.novel_info["project_id"])
            config_path = os.path.join(project_dir, "config.json")
            if not os.path.exists(config_path):
                messagebox.showerror("错误", "项目配置文件不存在")
                return
            
            # 检查是否已有大纲文件
            outline_path = os.path.join(project_dir, "00-大纲.md")
            if os.path.exists(outline_path):
                response = messagebox.askyesno("提示", "大纲文件已存在，是否继续生成？")
                if not response:
                    return
            
            with open(config_path, "r", encoding="utf-8") as f:
                project_config = json.load(f)
            
            chapter_count = 10
            if "章节数量" in project_config:
                if "自定义" in project_config["章节数量"]:
                    chapter_count = int(project_config["章节数量"])
                else:
                    match = re.search(r'\d+', project_config["章节数量"])
                    if match:
                        chapter_count = int(match.group())
            
            prompt = f"""你是一个专业的小说大纲创作助手。请根据以下信息创作一个详细的小说大纲。

小说信息：
- 名称：{project_config.get('小说名称', '未知')}
- 题材：{project_config.get('题材', '未知')}
- 主角设定：{project_config.get('主角设定', '未知')}
- 主角职业：{project_config.get('主角职业', '未知')}
- 主角性格：{project_config.get('主角性格', '未知')}
- 核心冲突：{project_config.get('核心冲突', '未知')}
- 章节数量：{chapter_count}章

请按以下格式生成大纲（Markdown 格式）：

# {project_config.get('小说名称', '未知')} 大纲

## 基本信息
- 题材：xxx
- 主角设定：xxx
- 主角职业/身份：xxx
- 主角性格：xxx
- 核心冲突：xxx
- 章节数量：xxx章

## 故事简介
（请用300-500字概括整个故事的核心剧情）

## 章节规划
### 第01章
- 标题：xxx
- 内容概要：xxx字左右
- 主要场景：xxx
- 故事要点：xxx

### 第02章
...（继续写完{chapter_count}章）

要求：
1. 每章都要有具体的内容概要（200-300字）
2. 每章结尾要设置悬念钩子，为下一章做铺垫
3. 整体故事要有起承转合，高潮迭起
4. 严格按照指定格式输出，不要省略任何章节
"""
            
            messagebox.showinfo("提示", "正在生成大纲，请稍候...")
            result = self.llm_client.chat(
                [{"role": "system", "content": "你是一个专业的小说创作助手，擅长创作引人入胜的故事大纲。"},
                 {"role": "user", "content": prompt}],
                temperature=0.8)
            
            # 保存大纲文件
            # 删除 <think></think> 之间的内容
            clean_result = re.sub(r'<think[^>]*>.*?</think>', '', result, flags=re.DOTALL | re.IGNORECASE)
            outline_path = os.path.join(project_dir, "00-大纲.md")
            with open(outline_path, "w", encoding="utf-8") as f:
                f.write(clean_result)
            
            messagebox.showinfo("成功", f"AI 大纲生成成功：{outline_path}")
        except Exception as e:
            messagebox.showerror("错误", f"生成大纲失败：{str(e)}")
            print(f"生成大纲错误: {str(e)}")
    
    def ai_create_character_profile(self):
        try:
            if not self.llm_client:
                messagebox.showerror("错误", "请先在'模型配置'页面配置 API 并保存")
                return
            
            if not self.novel_info.get("project_id"):
                messagebox.showerror("错误", "请先在第一阶段保存项目")
                return
            
            # 读取项目配置
            project_dir = os.path.join(self.projects_dir, self.novel_info["project_id"])
            config_path = os.path.join(project_dir, "config.json")
            if not os.path.exists(config_path):
                messagebox.showerror("错误", "项目配置文件不存在")
                return
            
            # 检查是否已有人物档案文件
            character_path = os.path.join(project_dir, "01-人物档案.md")
            if os.path.exists(character_path):
                response = messagebox.askyesno("提示", "人物档案文件已存在，是否继续生成？")
                if not response:
                    return
            
            with open(config_path, "r", encoding="utf-8") as f:
                project_config = json.load(f)
            
            outline_path = os.path.join(project_dir, "00-大纲.md")
            outline_content = ""
            if os.path.exists(outline_path):
                with open(outline_path, "r", encoding="utf-8") as f:
                    outline_content = f.read()
            
            story_outline = f"故事大纲：\n{outline_content[:2000]}" if outline_content else ""
            prompt = f"""你是一个专业的小说人物设定助手。请根据以下信息创作详细的人物档案。

小说信息：
- 名称：{project_config.get('小说名称', '未知')}
- 题材：{project_config.get('题材', '未知')}
- 主角设定：{project_config.get('主角设定', '未知')}
- 主角职业/身份：{project_config.get('主角职业', '未知')}
- 主角性格：{project_config.get('主角性格', '未知')}
- 核心冲突：{project_config.get('核心冲突', '未知')}

{story_outline}

请按以下格式生成人物档案（Markdown 格式）：

# {project_config.get('小说名称', '未知')} 人物档案

## 主角
- 姓名：
- 性别：
- 年龄：
- 职业/身份：
- 性格特点：
- 外貌特征：
- 背景故事：
- 核心动机/目标：
- 成长弧线：
- 与其他人物关系：

## 主要配角（2-4人）
### 配角1
- 姓名：
- 角色定位：
- 与主角关系：
- 性格特点：
- 作用：

### 配角2
...

## 反派/对立角色
- 姓名：
- 身份：
- 性格特点：
- 与主角的冲突：
- 背景故事：

## 配角（可多个）
### 配角名
- 角色定位：
- 与主角关系：
- 性格特点：

要求：
1. 人物性格要立体真实，有优点也有缺点
2. 每个角色都要有明确的动机和目标
3. 配角要能推动剧情发展
4. 严格按照指定格式输出
"""
            
            messagebox.showinfo("提示", "正在生成人物档案，请稍候...")
            result = self.llm_client.chat(
                [{"role": "system", "content": "你是一个专业的小说人物设定助手，擅长创作立体真实的人物角色。"},
                 {"role": "user", "content": prompt}],
                temperature=0.7)
            
            # 保存人物档案文件
            # 删除 <think></think> 之间的内容
            clean_result = re.sub(r'<think[^>]*>.*?</think>', '', result, flags=re.DOTALL | re.IGNORECASE)
            character_path = os.path.join(project_dir, "01-人物档案.md")
            with open(character_path, "w", encoding="utf-8") as f:
                f.write(clean_result)
            
            messagebox.showinfo("成功", f"AI 人物档案生成成功：{character_path}")
        except Exception as e:
            messagebox.showerror("错误", f"生成人物档案失败：{str(e)}")
            print(f"生成人物档案错误: {str(e)}")
    
    def confirm_plan(self):
        if not self.novel_info.get("project_id"):
            messagebox.showerror("错误", "请先在第一阶段保存项目")
            return
        
        project_dir = os.path.join(self.projects_dir, self.novel_info["project_id"])
        if not os.path.exists(project_dir):
            messagebox.showerror("错误", "项目文件夹不存在")
            return
        
        outline_path = os.path.join(project_dir, "00-大纲.md")
        character_path = os.path.join(project_dir, "01-人物档案.md")
        
        if not os.path.exists(outline_path) or not os.path.exists(character_path):
            messagebox.showerror("错误", "请先生成大纲和人物档案")
            return
        
        messagebox.showinfo("成功", "规划确认成功！可以开始创作了")
    
    def create_tab3(self):
        frame = ttk.Frame(self.tab3)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="选择小说：", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        self.novel_choice_var = tk.StringVar()
        self.novel_combo = ttk.Combobox(frame, textvariable=self.novel_choice_var, width=50)
        self.novel_combo.pack(anchor=tk.W, pady=5)
        
        refresh_novel_button = ttk.Button(frame, text="刷新小说列表", command=self.refresh_novel_list)
        refresh_novel_button.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="选择章节：", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        self.chapter_choice_var = tk.StringVar()
        self.chapter_combo = ttk.Combobox(frame, textvariable=self.chapter_choice_var, width=50)
        self.chapter_combo.pack(anchor=tk.W, pady=5)
        # 绑定选择变化事件
        self.chapter_combo.bind('<<ComboboxSelected>>', self.load_chapter_content)
        
        refresh_chapter_button = ttk.Button(frame, text="刷新章节列表", command=self.refresh_chapter_list)
        refresh_chapter_button.pack(anchor=tk.W, pady=5)
        
        ttk.Label(frame, text="章节内容：", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=5)
        self.chapter_text = tk.Text(frame, height=18, width=80)
        self.chapter_text.pack(anchor=tk.W, pady=5)
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(anchor=tk.W, pady=5)
        
        save_chapter_button = ttk.Button(btn_frame, text="保存章节", command=self.save_chapter)
        save_chapter_button.pack(side=tk.LEFT, padx=5)
        
        word_count_button = ttk.Button(btn_frame, text="检查字数", command=self.check_word_count)
        word_count_button.pack(side=tk.LEFT, padx=5)
        
        ai_write_button = ttk.Button(btn_frame, text="AI 续写章节", command=self.ai_write_chapter)
        ai_write_button.pack(side=tk.LEFT, padx=5)
        
        next_chapter_button = ttk.Button(frame, text="下一章", command=self.next_chapter)
        next_chapter_button.pack(anchor=tk.CENTER, pady=10)
    
    def refresh_novel_list(self):
        """刷新项目列表"""
        if not os.path.exists(self.projects_dir):
            messagebox.showinfo("提示", "还没有创建任何项目")
            return
        
        projects = []
        for project_id in os.listdir(self.projects_dir):
            project_dir = os.path.join(self.projects_dir, project_id)
            if os.path.isdir(project_dir):
                # 读取项目配置
                config_path = os.path.join(project_dir, "config.json")
                if os.path.exists(config_path):
                    with open(config_path, "r", encoding="utf-8") as f:
                        try:
                            config = json.load(f)
                            novel_name = config.get("小说名称", "未知")
                            projects.append(f"{project_id} - {novel_name}")
                        except:
                            projects.append(f"{project_id} - 未知")
                else:
                    projects.append(f"{project_id} - 未知")
        
        self.novel_combo['values'] = projects
    
    def load_chapter_content(self, event=None):
        if not self.novel_choice_var.get():
            return
        
        if not self.chapter_choice_var.get():
            return
        
        # 提取项目ID
        selected_project = self.novel_choice_var.get()
        project_id = selected_project.split(" - ")[0]
        
        project_dir = os.path.join(self.projects_dir, project_id)
        chapter_path = os.path.join(project_dir, f"{self.chapter_choice_var.get()}.md")
        
        if os.path.exists(chapter_path):
            with open(chapter_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            self.chapter_text.delete(1.0, tk.END)
            self.chapter_text.insert(1.0, content)
        else:
            # 如果文件不存在，清空文本框
            self.chapter_text.delete(1.0, tk.END)
    
    def refresh_chapter_list(self):
        if not self.novel_choice_var.get():
            messagebox.showerror("错误", "请先选择项目")
            return
        
        # 提取项目ID
        selected_project = self.novel_choice_var.get()
        project_id = selected_project.split(" - ")[0]
        
        project_dir = os.path.join(self.projects_dir, project_id)
        if not os.path.exists(project_dir):
            messagebox.showerror("错误", "项目文件夹不存在")
            return
        
        outline_path = os.path.join(project_dir, "00-大纲.md")
        if not os.path.exists(outline_path):
            messagebox.showerror("错误", "大纲文件不存在")
            return
        
        with open(outline_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        chapters = re.findall(r'### 第\s*(\d+)\s*章|第\s*(\d+)\s*章', content)
        chapter_list = []
        for ch in chapters:
            num = ch[0] if ch[0] else ch[1]
            chapter_list.append(f"第{int(num):02d}章")
        
        existing_chapters = []
        for file in os.listdir(project_dir):
            if file.startswith("第") and file.endswith(".md") and file != "00-大纲.md" and file != "01-人物档案.md":
                existing_chapters.append(file[:-3])
        
        all_chapters = list(set(chapter_list + existing_chapters))
        all_chapters.sort()
        
        self.chapter_combo['values'] = all_chapters
    
    def save_chapter(self):
        if not self.novel_choice_var.get():
            messagebox.showerror("错误", "请先选择项目")
            return
        
        if not self.chapter_choice_var.get():
            messagebox.showerror("错误", "请先选择章节")
            return
        
        # 提取项目ID
        selected_project = self.novel_choice_var.get()
        project_id = selected_project.split(" - ")[0]
        
        project_dir = os.path.join(self.projects_dir, project_id)
        chapter_path = os.path.join(project_dir, f"{self.chapter_choice_var.get()}.md")
        
        content = self.chapter_text.get(1.0, tk.END)
        
        # 删除 <think></think> 之间的内容
        clean_content = re.sub(r'<think[^>]*>.*?</think>', '', content, flags=re.DOTALL | re.IGNORECASE)
        
        with open(chapter_path, "w", encoding="utf-8") as f:
            f.write(clean_content)
        
        messagebox.showinfo("成功", f"章节保存成功：{chapter_path}")
    
    def check_word_count(self):
        if not self.novel_choice_var.get():
            messagebox.showerror("错误", "请先选择项目")
            return
        
        if not self.chapter_choice_var.get():
            messagebox.showerror("错误", "请先选择章节")
            return
        
        # 提取项目ID
        selected_project = self.novel_choice_var.get()
        project_id = selected_project.split(" - ")[0]
        
        project_dir = os.path.join(self.projects_dir, project_id)
        chapter_path = os.path.join(project_dir, f"{self.chapter_choice_var.get()}.md")
        
        if not os.path.exists(chapter_path):
            messagebox.showerror("错误", "章节文件不存在")
            return
        
        with open(chapter_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        text = re.sub(r'[\s\.,!\?;:"\'\(\)\[\]\{\}\-_=\+\*\/\\|`~<>]', '', content)
        word_count = len(text)
        
        if word_count < 3000:
            messagebox.showwarning("警告", f"字数不足！当前字数：{word_count}，建议至少3000字")
        else:
            messagebox.showinfo("提示", f"字数检查通过！当前字数：{word_count}")
    
    def ai_write_chapter(self):
        if not self.llm_client:
            messagebox.showerror("错误", "请先在'模型配置'页面配置 API 并保存")
            return
        
        if not self.novel_choice_var.get():
            messagebox.showerror("错误", "请先选择项目")
            return
        
        if not self.chapter_choice_var.get():
            messagebox.showerror("错误", "请先选择章节")
            return
        
        # 提取项目ID
        selected_project = self.novel_choice_var.get()
        project_id = selected_project.split(" - ")[0]
        
        project_dir = os.path.join(self.projects_dir, project_id)
        chapter_num = self.chapter_choice_var.get()
        
        outline_path = os.path.join(project_dir, "00-大纲.md")
        character_path = os.path.join(project_dir, "01-人物档案.md")
        
        # 计算上一章路径
        current_chapter_num = int(re.search(r'\d+', chapter_num).group())
        prev_chapter_num = current_chapter_num - 1
        if prev_chapter_num > 0:
            prev_chapter_path = os.path.join(project_dir, f"第{prev_chapter_num:02d}章.md")
        else:
            prev_chapter_path = ""
        
        outline_content = ""
        character_content = ""
        prev_content = ""
        
        if os.path.exists(outline_path):
            with open(outline_path, "r", encoding="utf-8") as f:
                outline_content = f.read()
        
        if os.path.exists(character_path):
            with open(character_path, "r", encoding="utf-8") as f:
                character_content = f.read()
        
        if prev_chapter_path and os.path.exists(prev_chapter_path):
            with open(prev_chapter_path, "r", encoding="utf-8") as f:
                prev_content = f.read()
        
        chapter_info = ""
        match = re.search(rf'### {chapter_num}[^\n]*\n(.*?)(?=###|\Z)', outline_content, re.DOTALL)
        if match:
            chapter_info = match.group(1).strip()
        
        chapter_info_text = f"本章大纲：\n{chapter_info[:1000]}" if chapter_info else ""
        character_text = f"人物档案：\n{character_content[:2000]}" if character_content else ""
        prev_content_text = f"上一章内容摘要：\n{prev_content[:500]}" if prev_content else ""
        prompt = f"""你是一个专业的中文小说作家。请根据以下信息创作小说章节。

小说名称：{selected_project.split(' - ')[1]}
章节：{chapter_num}

{chapter_info_text}

{character_text}

{prev_content_text}

请创作本章内容，要求：
1. 字数 3000-5000 字
2. 开头要有吸引力，设置悬念钩子（参考以下技巧）：
   - 开门见山式：以一个紧张冲突开场
   - 悬念设置式：抛出谜团吸引读者
   - 场景切入式：直接进入关键场景
3. 中间部分要有起伏，对话要符合人物性格
4. 结尾必须设置悬念钩子，为下一章做铺垫
5. 去除AI味，使用自然流畅的中文
6. 每段不要太长，长短句交替
7. 用具体动作和对话展示情感，不要直接陈述

请直接输出本章正文内容，不需要任何格式前缀。
"""
        
        try:
            messagebox.showinfo("提示", "正在创作章节，请稍候...")
            result = self.llm_client.chat(
                [{"role": "system", "content": "你是一个专业的中文小说作家，擅长创作引人入胜的故事，文笔流畅自然。"},
                 {"role": "user", "content": prompt}],
                temperature=0.8)
            
            # 删除 <think></think> 之间的内容
            clean_result = re.sub(r'<think[^>]*>.*?</think>', '', result, flags=re.DOTALL | re.IGNORECASE)
            
            self.chapter_text.delete(1.0, tk.END)
            self.chapter_text.insert(1.0, clean_result)
            
            chapter_path = os.path.join(project_dir, f"{chapter_num}.md")
            with open(chapter_path, "w", encoding="utf-8") as f:
                f.write(clean_result)
            
            messagebox.showinfo("成功", f"章节创作完成并已保存：{chapter_path}")
        except Exception as e:
            messagebox.showerror("错误", f"创作章节失败：{str(e)}")
            print(f"创作章节错误: {str(e)}")
    
    def next_chapter(self):
        if not self.novel_choice_var.get():
            messagebox.showerror("错误", "请先选择项目")
            return
        
        if not self.chapter_choice_var.get():
            messagebox.showerror("错误", "请先选择章节")
            return
        
        # 提取项目ID
        selected_project = self.novel_choice_var.get()
        project_id = selected_project.split(" - ")[0]
        
        current_chapter = int(re.search(r'\d+', self.chapter_choice_var.get()).group())
        next_chapter_num = current_chapter + 1
        next_chapter = f"第{next_chapter_num:02d}章"
        
        # 检查下一章是否存在于章节列表中
        chapter_list = list(self.chapter_combo['values'])
        if next_chapter not in chapter_list:
            messagebox.showinfo("提示", "已经是最后一章了")
            return
        
        # 切换到下一章
        self.chapter_choice_var.set(next_chapter)
        
        # 读取下一章内容（如果存在）
        project_dir = os.path.join(self.projects_dir, project_id)
        next_chapter_path = os.path.join(project_dir, f"{next_chapter}.md")
        
        if os.path.exists(next_chapter_path):
            with open(next_chapter_path, "r", encoding="utf-8") as f:
                content = f.read()
            self.chapter_text.delete(1.0, tk.END)
            self.chapter_text.insert(1.0, content)
        else:
            # 新章节，生成模板
            template = f"# {next_chapter}\n\n"
            template += "## 内容\n\n"
            template += "## 结尾钩子\n"
            self.chapter_text.delete(1.0, tk.END)
            self.chapter_text.insert(1.0, template)
    
    def create_tab4(self):
        frame = ttk.Frame(self.tab4)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="字数检查工具", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=10)
        
        ttk.Label(frame, text="选择章节文件：", font=('微软雅黑', 10)).pack(anchor=tk.W, pady=5)
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(frame, textvariable=self.file_path_var, width=60)
        file_entry.pack(anchor=tk.W, pady=5)
        
        browse_button = ttk.Button(frame, text="浏览", command=self.browse_file)
        browse_button.pack(anchor=tk.W, pady=5)
        
        check_button = ttk.Button(frame, text="检查字数", command=self.check_word_count_tool)
        check_button.pack(anchor=tk.W, pady=5)
        
        self.result_text = tk.Text(frame, height=5, width=80)
        self.result_text.pack(anchor=tk.W, pady=5)
        
        ttk.Separator(frame, orient='horizontal').pack(fill=tk.X, pady=20)
        
        ttk.Label(frame, text="AI 辅助工具", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=10)
        
        self.ai_prompt_text = tk.Text(frame, height=8, width=80)
        self.ai_prompt_text.pack(anchor=tk.W, pady=5)
        
        ai_ask_button = ttk.Button(frame, text="向 AI 提问", command=self.ai_ask)
        ai_ask_button.pack(anchor=tk.W, pady=5)
        
        self.ai_answer_text = tk.Text(frame, height=8, width=80)
        self.ai_answer_text.pack(anchor=tk.W, pady=5)
        
        ttk.Separator(frame, orient='horizontal').pack(fill=tk.X, pady=20)
        
        ttk.Label(frame, text="三大黄金法则", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=10)
        rules_text = "1. 展示而非讲述 - 用动作和对话表现，不要直接陈述\n"
        rules_text += "2. 冲突驱动剧情 - 每章必须有冲突或转折\n"
        rules_text += "3. 悬念承上启下 - 每章结尾必须留下钩子"
        ttk.Label(frame, text=rules_text, font=('微软雅黑', 10), justify=tk.LEFT).pack(anchor=tk.W, pady=5)
    
    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="选择章节文件",
            filetypes=[("Markdown files", "*.md"), ("All files", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
    
    def check_word_count_tool(self):
        file_path = self.file_path_var.get()
        if not file_path:
            messagebox.showerror("错误", "请选择文件")
            return
        
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "文件不存在")
            return
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        text = re.sub(r'[\s\.,!\?;:"\'\(\)\[\]\{\}\-_=\+\*\/\\|`~<>]', '', content)
        word_count = len(text)
        
        self.result_text.delete(1.0, tk.END)
        if word_count < 3000:
            self.result_text.insert(tk.END, f"字数不足！当前字数：{word_count}，建议至少3000字")
        else:
            self.result_text.insert(tk.END, f"字数检查通过！当前字数：{word_count}")
    
    def ai_ask(self):
        if not self.llm_client:
            messagebox.showerror("错误", "请先在'模型配置'页面配置 API 并保存")
            return
        
        prompt = self.ai_prompt_text.get(1.0, tk.END).strip()
        if not prompt:
            messagebox.showerror("错误", "请输入问题")
            return
        
        try:
            messagebox.showinfo("提示", "正在思考，请稍候...")
            result = self.llm_client.chat(
                [{"role": "system", "content": "你是一个专业的小说创作助手，可以帮助用户解答关于小说创作的各种问题。"},
                 {"role": "user", "content": prompt}],
                temperature=0.7)
            
            self.ai_answer_text.delete(1.0, tk.END)
            self.ai_answer_text.insert(1.0, result)
        except Exception as e:
            messagebox.showerror("错误", f"AI 响应失败：{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ChineseNovelistGUI(root)
    root.mainloop()