#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Oracle BLOB字段Python解析器
支持多种BLOB数据处理场景：
1. 读取BLOB内容并保存为文件
2. 将BLOB内容转换为字符串（如果是文本数据）
3. 处理图片BLOB数据
4. 解析特定格式的BLOB数据
"""

import os
import io
import json
import base64
from typing import Optional, Union, Dict, Any
from PIL import Image
import oracledb
from oracledb import DatabaseError


class OracleBlobReader:
    """Oracle BLOB数据读取器"""
    
    def __init__(self, connection_string: str, username: str, password: str):
        """
        初始化Oracle连接
        
        Args:
            connection_string: Oracle数据库连接字符串 (如: localhost:1521/XE)
            username: 数据库用户名
            password: 数据库密码
        """
        self.connection_string = connection_string
        self.username = username
        self.password = password
        self.connection = None
        
    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = oracledb.connect(
                user=self.username,
                password=self.password,
                dsn=self.connection_string
            )
            print("数据库连接成功")
        except DatabaseError as e:
            print(f"数据库连接失败: {e}")
            raise
            
    def disconnect(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            print("数据库连接已关闭")
            
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.disconnect()
        
    def read_blob_data(self, table_name: str, blob_column: str, 
                      where_clause: str = "", params: tuple = ()) -> Optional[bytes]:
        """
        读取BLOB数据
        
        Args:
            table_name: 表名
            blob_column: BLOB列名
            where_clause: WHERE条件 (如: "id = :1")
            params: 查询参数
            
        Returns:
            BLOB数据的字节内容
        """
        if not self.connection:
            raise RuntimeError("数据库未连接")
            
        try:
            cursor = self.connection.cursor()
            
            # 构建查询SQL
            sql = f"SELECT {blob_column} FROM {table_name}"
            if where_clause:
                sql += f" WHERE {where_clause}"
                
            cursor.execute(sql, params)
            result = cursor.fetchone()
            
            if result and result[0]:
                blob_data = result[0].read()
                cursor.close()
                return blob_data
            else:
                cursor.close()
                return None
                
        except DatabaseError as e:
            print(f"读取BLOB数据失败: {e}")
            raise
            
    def save_blob_to_file(self, blob_data: bytes, file_path: str) -> bool:
        """
        将BLOB数据保存为文件
        
        Args:
            blob_data: BLOB字节数据
            file_path: 保存文件路径
            
        Returns:
            保存是否成功
        """
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'wb') as f:
                f.write(blob_data)
                
            print(f"BLOB数据已保存到: {file_path}")
            return True
            
        except Exception as e:
            print(f"保存文件失败: {e}")
            return False
            
    def blob_to_string(self, blob_data: bytes, encoding: str = 'utf-8') -> str:
        """
        将BLOB数据转换为字符串
        
        Args:
            blob_data: BLOB字节数据
            encoding: 字符编码 (默认: utf-8)
            
        Returns:
            转换后的字符串
        """
        try:
            return blob_data.decode(encoding)
        except UnicodeDecodeError as e:
            print(f"字符串转换失败: {e}")
            # 尝试其他编码
            for enc in ['gbk', 'gb2312', 'latin-1']:
                try:
                    return blob_data.decode(enc)
                except UnicodeDecodeError:
                    continue
            raise ValueError("无法解码BLOB数据为字符串")
            
    def process_image_blob(self, blob_data: bytes, output_path: str = None) -> Dict[str, Any]:
        """
        处理图片BLOB数据
        
        Args:
            blob_data: 图片BLOB数据
            output_path: 输出图片路径 (可选)
            
        Returns:
            图片信息字典
        """
        try:
            # 使用PIL打开图片
            image = Image.open(io.BytesIO(blob_data))
            
            image_info = {
                'format': image.format,
                'mode': image.mode,
                'size': image.size,
                'width': image.width,
                'height': image.height,
                'has_transparency': image.mode in ('RGBA', 'LA') or 'transparency' in image.info
            }
            
            # 如果指定了输出路径，保存图片
            if output_path:
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                image.save(output_path)
                image_info['saved_path'] = output_path
                
            print(f"图片信息: {image_info}")
            return image_info
            
        except Exception as e:
            print(f"图片处理失败: {e}")
            raise
            
    def parse_json_blob(self, blob_data: bytes) -> Dict[str, Any]:
        """
        解析JSON格式的BLOB数据
        
        Args:
            blob_data: JSON BLOB数据
            
        Returns:
            解析后的JSON对象
        """
        try:
            json_str = self.blob_to_string(blob_data)
            return json.loads(json_str)
        except Exception as e:
            print(f"JSON解析失败: {e}")
            raise
            
    def parse_xml_blob(self, blob_data: bytes) -> str:
        """
        解析XML格式的BLOB数据
        
        Args:
            blob_data: XML BLOB数据
            
        Returns:
            XML字符串
        """
        try:
            return self.blob_to_string(blob_data)
        except Exception as e:
            print(f"XML解析失败: {e}")
            raise
            
    def blob_to_base64(self, blob_data: bytes) -> str:
        """
        将BLOB数据转换为Base64编码
        
        Args:
            blob_data: BLOB字节数据
            
        Returns:
            Base64编码字符串
        """
        return base64.b64encode(blob_data).decode('utf-8')
        
    def get_blob_info(self, blob_data: bytes) -> Dict[str, Any]:
        """
        获取BLOB数据的基本信息
        
        Args:
            blob_data: BLOB字节数据
            
        Returns:
            BLOB信息字典
        """
        return {
            'size_bytes': len(blob_data),
            'size_kb': round(len(blob_data) / 1024, 2),
            'size_mb': round(len(blob_data) / (1024 * 1024), 2),
            'is_empty': len(blob_data) == 0,
            'first_bytes_hex': blob_data[:16].hex() if blob_data else None
        }


def main():
    """使用示例"""
    # 数据库连接配置
    CONNECTION_STRING = "localhost:1521/XE"  # 请根据实际情况修改
    USERNAME = "your_username"  # 请修改为实际用户名
    PASSWORD = "your_password"  # 请修改为实际密码
    
    # 使用上下文管理器自动管理连接
    with OracleBlobReader(CONNECTION_STRING, USERNAME, PASSWORD) as blob_reader:
        
        # 示例1: 读取BLOB并保存为文件
        print("=== 示例1: 保存BLOB为文件 ===")
        blob_data = blob_reader.read_blob_data(
            table_name="your_table",
            blob_column="file_data",
            where_clause="id = :1",
            params=(1,)
        )
        
        if blob_data:
            blob_reader.save_blob_to_file(blob_data, "output/downloaded_file.bin")
            
            # 获取BLOB信息
            info = blob_reader.get_blob_info(blob_data)
            print(f"BLOB信息: {info}")
        
        # 示例2: 将BLOB转换为字符串
        print("\n=== 示例2: BLOB转字符串 ===")
        text_blob = blob_reader.read_blob_data(
            table_name="your_table",
            blob_column="text_data",
            where_clause="id = :1",
            params=(2,)
        )
        
        if text_blob:
            try:
                text_content = blob_reader.blob_to_string(text_blob)
                print(f"文本内容: {text_content[:100]}...")  # 只显示前100个字符
            except ValueError as e:
                print(f"文本转换失败: {e}")
        
        # 示例3: 处理图片BLOB
        print("\n=== 示例3: 处理图片BLOB ===")
        image_blob = blob_reader.read_blob_data(
            table_name="your_table",
            blob_column="image_data",
            where_clause="id = :1",
            params=(3,)
        )
        
        if image_blob:
            try:
                image_info = blob_reader.process_image_blob(
                    image_blob, 
                    "output/image.jpg"
                )
                print(f"图片处理完成: {image_info}")
            except Exception as e:
                print(f"图片处理失败: {e}")
        
        # 示例4: 解析JSON BLOB
        print("\n=== 示例4: 解析JSON BLOB ===")
        json_blob = blob_reader.read_blob_data(
            table_name="your_table",
            blob_column="json_data",
            where_clause="id = :1",
            params=(4,)
        )
        
        if json_blob:
            try:
                json_data = blob_reader.parse_json_blob(json_blob)
                print(f"JSON数据: {json_data}")
            except Exception as e:
                print(f"JSON解析失败: {e}")


if __name__ == "__main__":
    main()
