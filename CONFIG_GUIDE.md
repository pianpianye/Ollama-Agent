# AI Agent 配置文件说明文档

## 文件列表

- `.config.json` - 主配置文件（必需）
- `.hooks.json` - 自动任务配置文件（可选）

---

## 一、.config.json 配置说明

### 1. ollama 服务配置

| 字段     | 类型   | 默认值                   | 说明                  |
| -------- | ------ | ------------------------ | --------------------- |
| base_url | string | "http://localhost:11434" | Ollama服务地址        |
| timeout  | int    | 30                       | API请求超时时间（秒） |
| stream   | bool   | false                    | 是否启用流式输出      |

### 2. model 模型配置

| 字段           | 类型   | 默认值         | 说明                                                                    |
| -------------- | ------ | -------------- | ----------------------------------------------------------------------- |
| name           | string | "qwen2.5:1.5b" | 模型名称，可选：qwen2.5:1.5b(测试)、llama3.2:3b(平衡)、qwen2.5:7b(生产) |
| temperature    | float  | 0.7            | 生成创造性（0-1，越高越随机）                                           |
| top_p          | float  | 0.9            | 核采样参数                                                              |
| top_k          | int    | 40             | Top-K采样                                                               |
| num_predict    | int    | 512            | 最大生成token数                                                         |
| repeat_penalty | float  | 1.1            | 重复惩罚系数                                                            |

### 3. agent Agent基础配置

| 字段             | 类型   | 默认值       | 说明                               |
| ---------------- | ------ | ------------ | ---------------------------------- |
| name             | string | "LocalAgent" | Agent名称（显示用）                |
| version          | string | "1.0.0"      | 版本号（显示用）                   |
| max_file_size_mb | int    | 10           | 单次读取最大文件大小（MB）         |
| max_output_lines | int    | 1000         | 单次输出最大行数                   |
| command_timeout  | int    | 30           | PowerShell命令执行超时（秒）       |
| enable_logging   | bool   | false        | 是否启用日志记录                   |
| log_level        | string | "INFO"       | 日志级别：DEBUG/INFO/WARNING/ERROR |
| auto_check_model | bool   | true         | 启动时是否自动检查模型             |

### 4. security 安全配置（核心开关）

| 字段                 | 类型  | 默认值              | 说明                    |
| -------------------- | ----- | ------------------- | ----------------------- |
| dangerous_commands   | array | ["del","rm",...]    | 危险命令黑名单          |
| allowed_extensions   | array | ["txt","py",...]    | 允许操作的文件扩展名    |
| blocked_paths        | array | ["C:\\Windows",...] | 禁止访问的系统路径      |
| require_confirmation | bool  | true                | 删除/修改前是否需要确认 |
| max_command_length   | int   | 500                 | PowerShell命令最大长度  |

#### 写操作权限开关（🔴 核心安全开关）

| 字段                    | 类型 | 默认值 | 说明                     |
| ----------------------- | ---- | ------ | ------------------------ |
| allow_file_deletion     | bool | false  | 允许AI删除文件（危险）   |
| allow_file_modification | bool | false  | 允许AI修改文件内容       |
| allow_file_creation     | bool | false  | 允许AI创建新文件         |
| allow_folder_deletion   | bool | false  | 允许AI删除文件夹（危险） |
| allow_folder_creation   | bool | false  | 允许AI创建新文件夹       |

### 5. ui 界面配置

| 字段                    | 类型   | 默认值              | 说明             |
| ----------------------- | ------ | ------------------- | ---------------- |
| enable_colors           | bool   | true                | 是否启用彩色输出 |
| show_thinking_animation | bool   | true                | 是否显示思考动画 |
| show_timings            | bool   | true                | 是否显示操作耗时 |
| banner_enabled          | bool   | true                | 是否显示启动横幅 |
| prompt_symbol           | string | "$"                 | 命令提示符符号   |
| date_format             | string | "%Y-%m-%d %H:%M:%S" | 日期时间显示格式 |

### 6. file_operations 文件操作配置

| 字段                | 类型   | 默认值    | 说明                         |
| ------------------- | ------ | --------- | ---------------------------- |
| default_encoding    | string | "utf-8"   | 文件读写默认编码             |
| create_backup       | bool   | true      | 删除/修改前是否自动备份      |
| backup_folder       | string | ".Backup" | 备份文件夹名（点开头隐藏）   |
| backup_suffix       | string | ""        | 备份文件后缀（留空用时间戳） |
| show_file_preview   | bool   | true      | 修改前是否显示预览           |
| preview_lines       | int    | 20        | 预览显示行数                 |
| show_delete_preview | bool   | true      | 删除前是否显示预览           |
| hide_backup_folder  | bool   | true      | 是否隐藏备份文件夹           |

### 7. paths 路径配置

| 字段              | 类型   | 默认值                         | 说明         |
| ----------------- | ------ | ------------------------------ | ------------ |
| working_directory | string | "."                            | AI工作目录（相对路径） |
| config_directory  | string | "."                            | 配置文件目录（相对路径） |

---

## 二、.hooks.json 配置说明

### 字段说明

| 字段                | 类型   | 默认值             | 说明                            |
| ------------------- | ------ | ------------------ | ------------------------------- |
| enabled             | bool   | true               | 🔴 总开关：是否启用自动任务     |
| description         | string | "Auto audit tasks" | 描述信息（仅注释用）            |
| auto_tasks          | array  | []                 | 🔴 自动任务列表（自然语言描述） |
| custom_instructions | string | ""                 | 🔴 AI执行任务时的额外指导       |
| on_startup          | bool   | true               | 🔴 是否在启动时执行             |
| on_exit             | bool   | false              | 是否在退出时执行（暂未实现）    |
| tasks_before_prompt | bool   | true               | 是否在显示提示符前执行          |

### auto_tasks 任务示例

```json
"auto_tasks": [
  "列出当前目录下的所有Python文件",
  "检查agent.py文件的大小和行数",
  "显示当前日期和时间"
]
```
