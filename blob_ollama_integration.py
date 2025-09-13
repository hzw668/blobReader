#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BLOB读取器与Ollama大模型集成示例
实现智能文档分析和处理
"""

from blob_reader import OracleBlobReader
from ollama_client import OllamaClient
import os
import json
from typing import Optional, Dict, Any, List


class SmartBlobAnalyzer:
    """智能BLOB分析器"""
    
    def __init__(self, 
                 db_connection_string: str, 
                 db_username: str, 
                 db_password: str,
                 ollama_url: str = "http://localhost:11434"):
        """
        初始化智能BLOB分析器
        
        Args:
            db_connection_string: Oracle数据库连接字符串
            db_username: 数据库用户名
            db_password: 数据库密码
            ollama_url: Ollama服务地址
        """
        self.blob_reader = OracleBlobReader(db_connection_string, db_username, db_password)
        self.ollama_client = OllamaClient(ollama_url)
        self.model_name = None
        
    def initialize(self) -> bool:
        """
        初始化连接和模型
        
        Returns:
            初始化是否成功
        """
        try:
            # 检查数据库连接
            self.blob_reader.connect()
            print("✅ 数据库连接成功")
            
            # 检查Ollama连接
            if not self.ollama_client.check_connection():
                print("❌ Ollama服务连接失败")
                return False
            
            print("✅ Ollama服务连接成功")
            
            # 获取可用模型
            models = self.ollama_client.list_models()
            if not models:
                print("❌ 没有找到可用的Ollama模型")
                return False
            
            self.model_name = models[0]['name']
            print(f"🤖 使用模型: {self.model_name}")
            
            return True
            
        except Exception as e:
            print(f"❌ 初始化失败: {e}")
            return False
    
    def analyze_text_blob(self, 
                         table_name: str, 
                         blob_column: str, 
                         where_clause: str = "", 
                         params: tuple = (),
                         analysis_type: str = "summary") -> Optional[Dict[str, Any]]:
        """
        分析文本BLOB内容
        
        Args:
            table_name: 表名
            blob_column: BLOB列名
            where_clause: WHERE条件
            params: 查询参数
            analysis_type: 分析类型 (summary, sentiment, keywords, qa等)
            
        Returns:
            分析结果
        """
        try:
            # 读取BLOB数据
            blob_data = self.blob_reader.read_blob_data(
                table_name, blob_column, where_clause, params
            )
            
            if not blob_data:
                print("❌ 未找到BLOB数据")
                return None
            
            # 转换为文本
            try:
                text_content = self.blob_reader.blob_to_string(blob_data)
            except ValueError as e:
                print(f"❌ 文本转换失败: {e}")
                return None
            
            # 使用AI分析文本
            analysis_result = self.ollama_client.analyze_text(
                self.model_name, text_content, analysis_type
            )
            
            return {
                "blob_info": self.blob_reader.get_blob_info(blob_data),
                "text_content": text_content,
                "analysis_type": analysis_type,
                "analysis_result": analysis_result
            }
            
        except Exception as e:
            print(f"❌ 分析失败: {e}")
            return None
    
    def batch_analyze_documents(self, 
                              table_name: str, 
                              blob_column: str,
                              text_column: str = None,
                              limit: int = 10) -> List[Dict[str, Any]]:
        """
        批量分析文档
        
        Args:
            table_name: 表名
            blob_column: BLOB列名
            text_column: 文本列名（用于过滤）
            limit: 处理数量限制
            
        Returns:
            分析结果列表
        """
        results = []
        
        try:
            # 构建查询SQL
            sql = f"SELECT * FROM {table_name}"
            if text_column:
                sql += f" WHERE {text_column} IS NOT NULL"
            sql += f" AND ROWNUM <= {limit}"
            
            cursor = self.blob_reader.connection.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            print(f"📋 找到 {len(rows)} 条记录，开始批量分析...")
            
            for i, row in enumerate(rows, 1):
                print(f"\n处理第 {i}/{len(rows)} 条记录...")
                
                # 获取BLOB数据
                blob_data = row[0] if row[0] else None
                if not blob_data:
                    print("   ⚠️ 跳过空BLOB")
                    continue
                
                try:
                    # 转换为文本
                    text_content = self.blob_reader.blob_to_string(blob_data)
                    
                    # 如果文本太长，截取前1000字符
                    if len(text_content) > 1000:
                        text_content = text_content[:1000] + "..."
                    
                    # AI分析
                    summary = self.ollama_client.analyze_text(
                        self.model_name, text_content, "summary"
                    )
                    
                    keywords = self.ollama_client.analyze_text(
                        self.model_name, text_content, "keywords"
                    )
                    
                    results.append({
                        "record_id": i,
                        "blob_size": len(blob_data),
                        "text_preview": text_content[:100] + "..." if len(text_content) > 100 else text_content,
                        "summary": summary,
                        "keywords": keywords
                    })
                    
                    print(f"   ✅ 分析完成")
                    
                except Exception as e:
                    print(f"   ❌ 分析失败: {e}")
                    continue
            
            cursor.close()
            
        except Exception as e:
            print(f"❌ 批量分析失败: {e}")
        
        return results
    
    def intelligent_document_classification(self, 
                                         table_name: str, 
                                         blob_column: str,
                                         sample_size: int = 5) -> Dict[str, Any]:
        """
        智能文档分类
        
        Args:
            table_name: 表名
            blob_column: BLOB列名
            sample_size: 样本数量
            
        Returns:
            分类结果
        """
        try:
            # 获取样本数据
            cursor = self.blob_reader.connection.cursor()
            sql = f"SELECT * FROM {table_name} WHERE ROWNUM <= {sample_size}"
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            classifications = []
            
            for i, row in enumerate(rows, 1):
                blob_data = row[0] if row[0] else None
                if not blob_data:
                    continue
                
                try:
                    text_content = self.blob_reader.blob_to_string(blob_data)
                    
                    # 使用AI进行文档分类
                    classification_prompt = f"""
                    请分析以下文档内容，并判断它属于哪个类别：
                    1. 技术文档
                    2. 商业报告
                    3. 学术论文
                    4. 新闻文章
                    5. 其他
                    
                    文档内容：
                    {text_content[:500]}
                    
                    请只回答类别名称。
                    """
                    
                    classification = self.ollama_client.generate_text(
                        self.model_name, classification_prompt
                    )
                    
                    classifications.append({
                        "record_id": i,
                        "classification": classification.strip(),
                        "content_preview": text_content[:100] + "..."
                    })
                    
                except Exception as e:
                    print(f"记录 {i} 分类失败: {e}")
                    continue
            
            cursor.close()
            
            # 统计分类结果
            category_counts = {}
            for item in classifications:
                category = item["classification"]
                category_counts[category] = category_counts.get(category, 0) + 1
            
            return {
                "total_samples": len(classifications),
                "classifications": classifications,
                "category_summary": category_counts
            }
            
        except Exception as e:
            print(f"❌ 文档分类失败: {e}")
            return {}
    
    def generate_document_report(self, analysis_results: List[Dict[str, Any]]) -> str:
        """
        生成文档分析报告
        
        Args:
            analysis_results: 分析结果列表
            
        Returns:
            报告内容
        """
        try:
            # 准备报告数据
            report_data = {
                "total_documents": len(analysis_results),
                "total_size_kb": sum(result.get("blob_size", 0) for result in analysis_results) / 1024,
                "summaries": [result.get("summary", "") for result in analysis_results],
                "keywords": [result.get("keywords", "") for result in analysis_results]
            }
            
            # 使用AI生成报告
            report_prompt = f"""
            请根据以下文档分析数据生成一份专业的分析报告：
            
            文档总数: {report_data['total_documents']}
            总大小: {report_data['total_size_kb']:.2f} KB
            
            文档摘要:
            {chr(10).join([f"{i+1}. {summary}" for i, summary in enumerate(report_data['summaries'])])}
            
            关键词:
            {chr(10).join([f"{i+1}. {keywords}" for i, keywords in enumerate(report_data['keywords'])])}
            
            请生成一份包含以下内容的报告：
            1. 执行摘要
            2. 文档概览
            3. 主要发现
            4. 建议和结论
            """
            
            report = self.ollama_client.generate_text(
                self.model_name, report_prompt
            )
            
            return report
            
        except Exception as e:
            print(f"❌ 报告生成失败: {e}")
            return "报告生成失败"
    
    def close(self):
        """关闭连接"""
        self.blob_reader.disconnect()


def main():
    """主函数 - 集成示例"""
    print("BLOB读取器与Ollama大模型集成示例")
    print("=" * 50)
    
    # 数据库配置 - 请根据实际情况修改
    DB_CONFIG = {
        "connection_string": "localhost:1521/XE",
        "username": "hr",
        "password": "password"
    }
    
    # 创建智能分析器
    analyzer = SmartBlobAnalyzer(
        DB_CONFIG["connection_string"],
        DB_CONFIG["username"],
        DB_CONFIG["password"]
    )
    
    # 初始化
    if not analyzer.initialize():
        print("❌ 初始化失败，请检查配置")
        return
    
    try:
        # 示例1: 单个文档分析
        print("\n=== 示例1: 单个文档分析 ===")
        result = analyzer.analyze_text_blob(
            table_name="documents",
            blob_column="file_content",
            where_clause="doc_id = :1",
            params=(1001,),
            analysis_type="summary"
        )
        
        if result:
            print(f"文档大小: {result['blob_info']['size_kb']} KB")
            print(f"内容预览: {result['text_content'][:200]}...")
            print(f"AI摘要: {result['analysis_result']}")
        
        # 示例2: 批量文档分析
        print("\n=== 示例2: 批量文档分析 ===")
        batch_results = analyzer.batch_analyze_documents(
            table_name="documents",
            blob_column="file_content",
            limit=3
        )
        
        for result in batch_results:
            print(f"\n文档 {result['record_id']}:")
            print(f"  大小: {result['blob_size']} bytes")
            print(f"  摘要: {result['summary']}")
            print(f"  关键词: {result['keywords']}")
        
        # 示例3: 智能文档分类
        print("\n=== 示例3: 智能文档分类 ===")
        classification_result = analyzer.intelligent_document_classification(
            table_name="documents",
            blob_column="file_content",
            sample_size=3
        )
        
        if classification_result:
            print(f"样本总数: {classification_result['total_samples']}")
            print("分类结果:")
            for category, count in classification_result['category_summary'].items():
                print(f"  {category}: {count} 个文档")
        
        # 示例4: 生成分析报告
        print("\n=== 示例4: 生成分析报告 ===")
        if batch_results:
            report = analyzer.generate_document_report(batch_results)
            print("分析报告:")
            print(report)
        
    except Exception as e:
        print(f"❌ 示例执行失败: {e}")
    
    finally:
        analyzer.close()
        print("\n✅ 连接已关闭")


if __name__ == "__main__":
    main()
