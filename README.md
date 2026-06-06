# Ollama-Agent

基于 Ollama 本地模型的智能 AI 代理，支持自然语言操作文件和执行命令。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

## ✨ 功能特性

- 🗂️ **自然语言文件操作** - 创建、读取、修改、删除文件和文件夹
- 📊 **代码审计** - 自动分析代码质量、统计代码行数
- 🔒 **安全权限控制** - 只读/读写模式切换，防止误操作
- 💾 **自动备份** - 删除/修改文件前自动备份到隐藏文件夹
- ⚡ **命令执行** - 支持 PowerShell/Shell 命令直接执行
- 🎨 **友好界面** - 彩色输出、思考动画、耗时显示

## 📋 系统要求

- Python 3.7+
- Ollama（已安装并运行）
- 显存：1.5B模型约2GB，7B模型约8GB

## 🚀 快速开始

### 1. 安装 Ollama

```bash
# 访问 https://ollama.ai 下载安装
ollama serve  # 启动服务
ollama pull qwen2.5:1.5b  # 下载模型
```
