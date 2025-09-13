#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ollama本地大模型客户端
支持调用本地部署的Ollama大模型进行文本生成和分析
"""

import requests
import json
import time
from typing import Optional, Dict, Any, List, Generator
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OllamaClient:
    """Ollama本地大模型客户端"""
    
    def __init__(self, base_url: str = "http://localhost:11434", timeout: int = 30):
        """
        初始化Ollama客户端
        
        Args:
            base_url: Ollama服务地址，默认为本地11434端口
            timeout: 请求超时时间（秒）
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        
    def check_connection(self) -> bool:
        """
        检查Ollama服务是否可用
        
        Returns:
            服务是否可用
        """
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.RequestException as e:
            logger.error(f"连接Ollama服务失败: {e}")
            return False
    
    def list_models(self) -> List[Dict[str, Any]]:
        """
        获取已安装的模型列表
        
        Returns:
            模型列表
        """
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            return data.get('models', [])
        except requests.RequestException as e:
            logger.error(f"获取模型列表失败: {e}")
            return []
    
    def generate_text(self, 
                    model: str, 
                    prompt: str, 
                    stream: bool = False,
                    options: Optional[Dict[str, Any]] = None) -> str:
        """
        生成文本
        
        Args:
            model: 模型名称
            prompt: 输入提示词
            stream: 是否流式输出
            options: 模型参数选项
            
        Returns:
            生成的文本
        """
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": stream
        }
        
        if options:
            payload["options"] = options
            
        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            if stream:
                return self._handle_stream_response(response)
            else:
                data = response.json()
                return data.get('response', '')
                
        except requests.RequestException as e:
            logger.error(f"文本生成失败: {e}")
            raise
    
    def generate_stream(self, 
                       model: str, 
                       prompt: str,
                       options: Optional[Dict[str, Any]] = None) -> Generator[str, None, None]:
        """
        流式生成文本
        
        Args:
            model: 模型名称
            prompt: 输入提示词
            options: 模型参数选项
            
        Yields:
            生成的文本片段
        """
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": True
        }
        
        if options:
            payload["options"] = options
            
        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json=payload,
                stream=True,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line.decode('utf-8'))
                        if 'response' in data:
                            yield data['response']
                        if data.get('done', False):
                            break
                    except json.JSONDecodeError:
                        continue
                        
        except requests.RequestException as e:
            logger.error(f"流式生成失败: {e}")
            raise
    
    def chat(self, 
             model: str, 
             messages: List[Dict[str, str]], 
             stream: bool = False,
             options: Optional[Dict[str, Any]] = None) -> str:
        """
        对话模式
        
        Args:
            model: 模型名称
            messages: 消息列表，格式: [{"role": "user", "content": "..."}]
            stream: 是否流式输出
            options: 模型参数选项
            
        Returns:
            回复内容
        """
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream
        }
        
        if options:
            payload["options"] = options
            
        try:
            response = self.session.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            if stream:
                return self._handle_stream_response(response)
            else:
                data = response.json()
                return data.get('message', {}).get('content', '')
                
        except requests.RequestException as e:
            logger.error(f"对话失败: {e}")
            raise
    
    def analyze_text(self, 
                    model: str, 
                    text: str, 
                    analysis_type: str = "summary",
                    options: Optional[Dict[str, Any]] = None) -> str:
        """
        文本分析
        
        Args:
            model: 模型名称
            text: 待分析文本
            analysis_type: 分析类型 (summary, sentiment, keywords, translation等)
            options: 模型参数选项
            
        Returns:
            分析结果
        """
        prompts = {
            "summary": f"请为以下文本生成一个简洁的摘要：\n\n{text}",
            "sentiment": f"请分析以下文本的情感倾向（正面/负面/中性）：\n\n{text}",
            "keywords": f"请从以下文本中提取关键词：\n\n{text}",
            "translation": f"请将以下文本翻译成英文：\n\n{text}",
            "qa": f"请根据以下文本回答问题：\n\n{text}\n\n问题：这段文本的主要内容是什么？"
        }
        
        prompt = prompts.get(analysis_type, prompts["summary"])
        
        return self.generate_text(model, prompt, options=options)
    
    def _handle_stream_response(self, response) -> str:
        """处理流式响应"""
        full_response = ""
        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line.decode('utf-8'))
                    if 'response' in data:
                        full_response += data['response']
                    if data.get('done', False):
                        break
                except json.JSONDecodeError:
                    continue
        return full_response
    
    def pull_model(self, model_name: str) -> bool:
        """
        下载模型
        
        Args:
            model_name: 模型名称
            
        Returns:
            是否成功
        """
        try:
            response = self.session.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name},
                timeout=300  # 下载可能需要较长时间
            )
            response.raise_for_status()
            logger.info(f"模型 {model_name} 下载完成")
            return True
        except requests.RequestException as e:
            logger.error(f"模型下载失败: {e}")
            return False
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        获取模型信息
        
        Args:
            model_name: 模型名称
            
        Returns:
            模型信息
        """
        try:
            response = self.session.post(
                f"{self.base_url}/api/show",
                json={"name": model_name},
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"获取模型信息失败: {e}")
            return None


def main():
    """使用示例"""
    print("=== Ollama客户端使用示例 ===")
    
    # 创建客户端
    client = OllamaClient()
    
    # 检查连接
    if not client.check_connection():
        print("❌ 无法连接到Ollama服务，请确保Ollama已启动")
        print("启动命令: ollama serve")
        return
    
    print("✅ Ollama服务连接成功")
    
    # 获取模型列表
    models = client.list_models()
    if not models:
        print("❌ 没有找到已安装的模型")
        print("请先下载模型，例如: ollama pull llama2:7b")
        return
    
    print(f"📋 已安装的模型: {[model['name'] for model in models]}")
    
    # 使用第一个可用模型
    model_name = models[0]['name']
    print(f"🤖 使用模型: {model_name}")
    
    # 示例1: 基本文本生成
    print("\n=== 示例1: 基本文本生成 ===")
    try:
        response = client.generate_text(
            model=model_name,
            prompt="请简单介绍一下人工智能的发展历史。",
            options={"temperature": 0.7, "max_tokens": 200}
        )
        print(f"回复: {response}")
    except Exception as e:
        print(f"生成失败: {e}")
    
    # 示例2: 对话模式
    print("\n=== 示例2: 对话模式 ===")
    try:
        messages = [
            {"role": "user", "content": "你好，请介绍一下你自己。"}
        ]
        response = client.chat(model=model_name, messages=messages)
        print(f"回复: {response}")
    except Exception as e:
        print(f"对话失败: {e}")
    
    # 示例3: 文本分析
    print("\n=== 示例3: 文本分析 ===")
    sample_text = """
    人工智能（AI）是计算机科学的一个分支，它企图了解智能的实质，
    并生产出一种新的能以人类智能相似的方式做出反应的智能机器。
    该领域的研究包括机器人、语言识别、图像识别、自然语言处理和专家系统等。
    """
    
    try:
        # 摘要分析
        summary = client.analyze_text(model_name, sample_text, "summary")
        print(f"摘要: {summary}")
        
        # 关键词提取
        keywords = client.analyze_text(model_name, sample_text, "keywords")
        print(f"关键词: {keywords}")
    except Exception as e:
        print(f"分析失败: {e}")
    
    # 示例4: 流式生成
    print("\n=== 示例4: 流式生成 ===")
    try:
        print("流式回复: ", end="", flush=True)
        for chunk in client.generate_stream(
            model=model_name,
            prompt="请写一首关于春天的短诗。"
        ):
            print(chunk, end="", flush=True)
        print()  # 换行
    except Exception as e:
        print(f"流式生成失败: {e}")


if __name__ == "__main__":
    main()
