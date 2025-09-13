#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ollama本地大模型调用示例程序
演示各种使用场景和功能
"""

from ollama_client import OllamaClient
import time
import json


def example_basic_usage():
    """基本使用示例"""
    print("=== Ollama基本使用示例 ===")
    
    # 创建客户端
    client = OllamaClient()
    
    # 检查服务状态
    if not client.check_connection():
        print("❌ Ollama服务未启动，请先启动服务:")
        print("   1. 安装Ollama: https://ollama.com/download")
        print("   2. 启动服务: ollama serve")
        print("   3. 下载模型: ollama pull llama2:7b")
        return False
    
    print("✅ Ollama服务连接成功")
    
    # 获取可用模型
    models = client.list_models()
    if not models:
        print("❌ 没有找到已安装的模型")
        print("请先下载模型: ollama pull llama2:7b")
        return False
    
    print(f"📋 可用模型: {[model['name'] for model in models]}")
    
    # 使用第一个模型
    model_name = models[0]['name']
    print(f"🤖 使用模型: {model_name}")
    
    return client, model_name


def example_text_generation(client, model_name):
    """文本生成示例"""
    print("\n=== 文本生成示例 ===")
    
    prompts = [
        "请介绍一下Python编程语言的特点。",
        "写一个关于春天的短诗。",
        "解释什么是机器学习。",
        "请推荐几本好书。"
    ]
    
    for i, prompt in enumerate(prompts, 1):
        print(f"\n{i}. 提示词: {prompt}")
        try:
            response = client.generate_text(
                model=model_name,
                prompt=prompt,
                options={
                    "temperature": 0.7,
                    "max_tokens": 150
                }
            )
            print(f"   回复: {response}")
        except Exception as e:
            print(f"   ❌ 生成失败: {e}")


def example_chat_conversation(client, model_name):
    """对话示例"""
    print("\n=== 对话示例 ===")
    
    messages = [
        {"role": "user", "content": "你好，请介绍一下你自己。"},
        {"role": "assistant", "content": "你好！我是一个AI助手，可以帮助你回答问题、提供信息和进行对话。"},
        {"role": "user", "content": "你能帮我做什么？"},
        {"role": "assistant", "content": "我可以帮助你进行文本生成、回答问题、翻译、总结、写作等多种任务。"},
        {"role": "user", "content": "请给我一些学习编程的建议。"}
    ]
    
    try:
        response = client.chat(model=model_name, messages=messages)
        print(f"对话回复: {response}")
    except Exception as e:
        print(f"❌ 对话失败: {e}")


def example_text_analysis(client, model_name):
    """文本分析示例"""
    print("\n=== 文本分析示例 ===")
    
    sample_text = """
    人工智能（Artificial Intelligence，简称AI）是计算机科学的一个分支，
    它企图了解智能的实质，并生产出一种新的能以人类智能相似的方式做出反应的智能机器。
    该领域的研究包括机器人、语言识别、图像识别、自然语言处理和专家系统等。
    人工智能从诞生以来，理论和技术日益成熟，应用领域也不断扩大。
    """
    
    analysis_types = [
        ("summary", "摘要"),
        ("keywords", "关键词提取"),
        ("sentiment", "情感分析"),
        ("translation", "翻译")
    ]
    
    for analysis_type, description in analysis_types:
        print(f"\n{description}:")
        try:
            result = client.analyze_text(
                model=model_name,
                text=sample_text,
                analysis_type=analysis_type
            )
            print(f"   {result}")
        except Exception as e:
            print(f"   ❌ 分析失败: {e}")


def example_streaming_generation(client, model_name):
    """流式生成示例"""
    print("\n=== 流式生成示例 ===")
    
    prompt = "请写一个关于未来科技的科幻故事开头。"
    print(f"提示词: {prompt}")
    print("流式回复: ", end="", flush=True)
    
    try:
        for chunk in client.generate_stream(
            model=model_name,
            prompt=prompt,
            options={"temperature": 0.8}
        ):
            print(chunk, end="", flush=True)
            time.sleep(0.05)  # 模拟打字效果
        print()  # 换行
    except Exception as e:
        print(f"\n❌ 流式生成失败: {e}")


def example_model_management(client):
    """模型管理示例"""
    print("\n=== 模型管理示例 ===")
    
    # 获取模型列表
    models = client.list_models()
    print(f"已安装模型数量: {len(models)}")
    
    for model in models:
        print(f"📦 模型: {model['name']}")
        print(f"   大小: {model.get('size', '未知')} bytes")
        print(f"   修改时间: {model.get('modified_at', '未知')}")
        
        # 获取详细模型信息
        model_info = client.get_model_info(model['name'])
        if model_info:
            print(f"   参数: {model_info.get('parameter_size', '未知')}")
            print(f"   量化: {model_info.get('quantization_level', '未知')}")


def example_custom_options(client, model_name):
    """自定义参数示例"""
    print("\n=== 自定义参数示例 ===")
    
    prompt = "请写一首关于秋天的诗。"
    
    # 不同温度设置
    temperatures = [0.1, 0.5, 0.9]
    
    for temp in temperatures:
        print(f"\n温度 {temp}:")
        try:
            response = client.generate_text(
                model=model_name,
                prompt=prompt,
                options={
                    "temperature": temp,
                    "max_tokens": 100,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1
                }
            )
            print(f"   {response}")
        except Exception as e:
            print(f"   ❌ 生成失败: {e}")


def example_error_handling():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===")
    
    # 使用错误的URL
    print("1. 测试连接错误:")
    client = OllamaClient("http://localhost:9999")
    if not client.check_connection():
        print("   ✅ 正确检测到连接错误")
    
    # 使用不存在的模型
    print("\n2. 测试模型错误:")
    client = OllamaClient()
    if client.check_connection():
        try:
            response = client.generate_text(
                model="nonexistent-model",
                prompt="测试"
            )
        except Exception as e:
            print(f"   ✅ 正确捕获模型错误: {e}")


def interactive_mode(client, model_name):
    """交互模式"""
    print("\n=== 交互模式 ===")
    print("输入 'quit' 或 'exit' 退出")
    print("输入 'clear' 清空对话历史")
    
    messages = []
    
    while True:
        try:
            user_input = input("\n👤 你: ").strip()
            
            if user_input.lower() in ['quit', 'exit']:
                print("👋 再见！")
                break
            
            if user_input.lower() == 'clear':
                messages = []
                print("🧹 对话历史已清空")
                continue
            
            if not user_input:
                continue
            
            # 添加用户消息
            messages.append({"role": "user", "content": user_input})
            
            # 获取AI回复
            print("🤖 AI: ", end="", flush=True)
            response = client.chat(model=model_name, messages=messages)
            print(response)
            
            # 添加AI回复到历史
            messages.append({"role": "assistant", "content": response})
            
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e:
            print(f"\n❌ 错误: {e}")


def main():
    """主函数"""
    print("Ollama本地大模型调用示例程序")
    print("=" * 50)
    
    # 基本使用示例
    result = example_basic_usage()
    if not result:
        return
    
    client, model_name = result
    
    # 运行各种示例
    example_text_generation(client, model_name)
    example_chat_conversation(client, model_name)
    example_text_analysis(client, model_name)
    example_streaming_generation(client, model_name)
    example_model_management(client)
    example_custom_options(client, model_name)
    example_error_handling()
    
    # 询问是否进入交互模式
    print("\n" + "=" * 50)
    choice = input("是否进入交互模式？(y/n): ").strip().lower()
    if choice in ['y', 'yes', '是']:
        interactive_mode(client, model_name)
    
    print("\n示例程序结束！")


if __name__ == "__main__":
    main()
