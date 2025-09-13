# 快速开始指南

## 1. 环境准备

### 安装Python依赖
```bash
pip install -r requirements.txt
```

### 安装和启动Ollama
```bash
# 下载并安装Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 启动Ollama服务
ollama serve

# 下载模型（推荐Llama2）
ollama pull llama2:7b
```

## 2. 基本使用

### 纯Ollama使用
```python
from ollama_client import OllamaClient

# 创建客户端
client = OllamaClient()

# 检查连接
if client.check_connection():
    models = client.list_models()
    model_name = models[0]['name']
    
    # 生成文本
    response = client.generate_text(
        model=model_name,
        prompt="请介绍一下Python编程语言。"
    )
    print(response)
```

### 运行示例程序
```bash
# 运行Ollama示例
python ollama_example.py

# 运行集成示例（需要数据库）
python blob_ollama_integration.py
```

## 3. 常见问题

### Q: Ollama连接失败
A: 确保Ollama服务已启动：`ollama serve`

### Q: 没有可用模型
A: 下载模型：`ollama pull llama2:7b`

### Q: 模型响应慢
A: 这是正常现象，大模型需要时间处理

### Q: 内存不足
A: 尝试使用更小的模型或增加系统内存

## 4. 下一步

- 查看 `README.md` 了解详细功能
- 运行 `python ollama_example.py` 体验各种功能
- 根据需要修改数据库连接配置
- 探索智能文档分析功能
