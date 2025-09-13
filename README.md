# Oracle BLOB字段Python解析器 + Ollama大模型集成

这是一个用于处理Oracle数据库BLOB字段的Python工具库，支持多种BLOB数据处理场景，并集成了Ollama本地大模型，实现智能文档分析功能。

## 功能特性

### BLOB处理功能
- ✅ 读取BLOB内容并保存为文件
- ✅ 将BLOB内容转换为字符串（支持多种编码）
- ✅ 处理图片BLOB数据（使用PIL）
- ✅ 解析特定格式的BLOB数据（JSON、XML等）
- ✅ 获取BLOB基本信息（大小、格式等）
- ✅ Base64编码转换
- ✅ 批量处理支持
- ✅ 完善的错误处理机制

### AI智能分析功能
- ✅ 集成Ollama本地大模型
- ✅ 智能文档摘要生成
- ✅ 文档内容分析（情感、关键词提取）
- ✅ 智能文档分类
- ✅ 批量文档处理
- ✅ 自动生成分析报告
- ✅ 流式文本生成
- ✅ 对话式交互

## 安装依赖

```bash
pip install -r requirements.txt
```

## Ollama环境准备

### 1. 安装Ollama

**Windows:**
- 访问 [Ollama官网](https://ollama.com/download) 下载安装包
- 双击运行安装程序

**macOS/Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. 启动Ollama服务

```bash
ollama serve
```

### 3. 下载模型

```bash
# 下载Llama2 7B模型（推荐）
ollama pull llama2:7b

# 或下载其他模型
ollama pull mistral:7b
ollama pull codellama:7b
```

### 4. 验证安装

```bash
# 检查已安装的模型
ollama list

# 测试模型
ollama run llama2:7b
```

## 快速开始

### 基本使用

```python
from blob_reader import OracleBlobReader

# 创建连接
with OracleBlobReader("localhost:1521/XE", "username", "password") as reader:
    
    # 读取BLOB数据
    blob_data = reader.read_blob_data(
        table_name="documents",
        blob_column="file_content",
        where_clause="id = :1",
        params=(1,)
    )
    
    # 保存为文件
    if blob_data:
        reader.save_blob_to_file(blob_data, "output/document.pdf")
```

### 处理文本BLOB

```python
# 读取文本BLOB
text_blob = reader.read_blob_data("text_table", "content", "id = :1", (1,))

if text_blob:
    # 转换为字符串
    text_content = reader.blob_to_string(text_blob, 'utf-8')
    print(text_content)
```

### 处理图片BLOB

```python
# 读取图片BLOB
image_blob = reader.read_blob_data("images", "image_data", "id = :1", (1,))

if image_blob:
    # 处理图片
    image_info = reader.process_image_blob(image_blob, "output/image.jpg")
    print(f"图片尺寸: {image_info['width']}x{image_info['height']}")
```

### 解析JSON BLOB

```python
# 读取JSON BLOB
json_blob = reader.read_blob_data("config", "json_data", "id = :1", (1,))

if json_blob:
    # 解析JSON
    config_data = reader.parse_json_blob(json_blob)
    print(config_data)
```

## Ollama大模型使用

### 基本使用

```python
from ollama_client import OllamaClient

# 创建客户端
client = OllamaClient()

# 检查连接
if client.check_connection():
    print("✅ Ollama服务连接成功")
    
    # 获取可用模型
    models = client.list_models()
    model_name = models[0]['name']
    
    # 生成文本
    response = client.generate_text(
        model=model_name,
        prompt="请介绍一下人工智能的发展历史。"
    )
    print(response)
```

### 对话模式

```python
# 对话模式
messages = [
    {"role": "user", "content": "你好，请介绍一下你自己。"}
]
response = client.chat(model=model_name, messages=messages)
print(response)
```

### 文本分析

```python
# 文本分析
text = "这是一段需要分析的文本内容..."
summary = client.analyze_text(model_name, text, "summary")
keywords = client.analyze_text(model_name, text, "keywords")
sentiment = client.analyze_text(model_name, text, "sentiment")
```

### 流式生成

```python
# 流式生成
for chunk in client.generate_stream(model_name, "请写一首诗"):
    print(chunk, end="", flush=True)
```

## 智能BLOB分析

### 集成使用

```python
from blob_ollama_integration import SmartBlobAnalyzer

# 创建智能分析器
analyzer = SmartBlobAnalyzer(
    db_connection_string="localhost:1521/XE",
    db_username="hr",
    db_password="password"
)

# 初始化
if analyzer.initialize():
    # 分析单个文档
    result = analyzer.analyze_text_blob(
        table_name="documents",
        blob_column="file_content",
        where_clause="doc_id = :1",
        params=(1001,),
        analysis_type="summary"
    )
    
    if result:
        print(f"文档摘要: {result['analysis_result']}")
    
    # 批量分析
    batch_results = analyzer.batch_analyze_documents(
        table_name="documents",
        blob_column="file_content",
        limit=10
    )
    
    # 生成报告
    report = analyzer.generate_document_report(batch_results)
    print(report)
```

## API参考

### OracleBlobReader类

#### 初始化
```python
OracleBlobReader(connection_string, username, password)
```

#### 主要方法

- `read_blob_data(table_name, blob_column, where_clause="", params=())` - 读取BLOB数据
- `save_blob_to_file(blob_data, file_path)` - 保存BLOB为文件
- `blob_to_string(blob_data, encoding='utf-8')` - BLOB转字符串
- `process_image_blob(blob_data, output_path=None)` - 处理图片BLOB
- `parse_json_blob(blob_data)` - 解析JSON BLOB
- `parse_xml_blob(blob_data)` - 解析XML BLOB
- `blob_to_base64(blob_data)` - BLOB转Base64
- `get_blob_info(blob_data)` - 获取BLOB信息

## 示例数据表结构

```sql
-- 文档表
CREATE TABLE documents (
    doc_id NUMBER PRIMARY KEY,
    doc_name VARCHAR2(100),
    file_content BLOB,
    created_date DATE DEFAULT SYSDATE
);

-- 文本数据表
CREATE TABLE text_data (
    text_id NUMBER PRIMARY KEY,
    title VARCHAR2(100),
    content BLOB,
    encoding VARCHAR2(20) DEFAULT 'UTF-8'
);

-- 图片表
CREATE TABLE images (
    img_id NUMBER PRIMARY KEY,
    img_name VARCHAR2(100),
    image_data BLOB,
    image_type VARCHAR2(20)
);

-- 配置数据表
CREATE TABLE config_data (
    config_id NUMBER PRIMARY KEY,
    config_name VARCHAR2(100),
    json_config BLOB
);
```

## 运行示例

```bash
# 运行BLOB读取器示例
python example_usage.py

# 运行主程序示例
python blob_reader.py

# 运行Ollama客户端示例
python ollama_example.py

# 运行集成示例（需要数据库连接）
python blob_ollama_integration.py
```

## 注意事项

### BLOB处理注意事项
1. 确保Oracle数据库连接信息正确
2. 根据实际表结构调整查询参数
3. 大文件处理时注意内存使用
4. 图片处理需要PIL库支持
5. 文本编码可能需要根据实际情况调整

### Ollama使用注意事项
1. 确保Ollama服务已启动（`ollama serve`）
2. 至少下载一个模型（如：`ollama pull llama2:7b`）
3. 模型首次运行可能需要较长时间
4. 大模型需要足够的内存和存储空间
5. 建议使用GPU加速（如果可用）
6. 网络环境可能影响模型下载速度

## 错误处理

该库包含完善的错误处理机制：

### BLOB处理错误
- 数据库连接错误
- BLOB数据读取错误
- 文件保存错误
- 编码转换错误
- 图片处理错误
- JSON/XML解析错误

### Ollama错误处理
- Ollama服务连接错误
- 模型不存在错误
- 请求超时错误
- 模型响应错误
- 网络连接错误
- 参数配置错误

## 许可证

MIT License
