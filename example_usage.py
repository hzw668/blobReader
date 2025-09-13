#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Oracle BLOB读取器使用示例
演示各种BLOB数据处理场景
"""

from blob_reader import OracleBlobReader
import os


def example_basic_usage():
    """基本使用示例"""
    print("=== Oracle BLOB读取器基本使用示例 ===")
    
    # 数据库连接配置 - 请根据实际情况修改
    CONNECTION_STRING = "localhost:1521/XE"
    USERNAME = "hr"  # 示例用户名
    PASSWORD = "password"  # 示例密码
    
    try:
        # 使用上下文管理器自动管理连接
        with OracleBlobReader(CONNECTION_STRING, USERNAME, PASSWORD) as reader:
            
            # 示例1: 读取并保存文件BLOB
            print("\n1. 读取文件BLOB并保存:")
            file_blob = reader.read_blob_data(
                table_name="documents",
                blob_column="file_content",
                where_clause="doc_id = :1",
                params=(1001,)
            )
            
            if file_blob:
                success = reader.save_blob_to_file(file_blob, "downloads/document.pdf")
                if success:
                    print("✓ 文件保存成功")
                
                # 显示BLOB信息
                info = reader.get_blob_info(file_blob)
                print(f"文件大小: {info['size_kb']} KB")
            
            # 示例2: 读取文本BLOB
            print("\n2. 读取文本BLOB:")
            text_blob = reader.read_blob_data(
                table_name="text_data",
                blob_column="content",
                where_clause="text_id = :1",
                params=(2001,)
            )
            
            if text_blob:
                try:
                    text_content = reader.blob_to_string(text_blob, 'utf-8')
                    print(f"文本内容预览: {text_content[:200]}...")
                except ValueError as e:
                    print(f"文本解码失败: {e}")
            
            # 示例3: 处理图片BLOB
            print("\n3. 处理图片BLOB:")
            image_blob = reader.read_blob_data(
                table_name="images",
                blob_column="image_data",
                where_clause="img_id = :1",
                params=(3001,)
            )
            
            if image_blob:
                try:
                    image_info = reader.process_image_blob(
                        image_blob, 
                        "downloads/image.jpg"
                    )
                    print(f"✓ 图片处理完成")
                    print(f"图片格式: {image_info['format']}")
                    print(f"图片尺寸: {image_info['width']}x{image_info['height']}")
                except Exception as e:
                    print(f"图片处理失败: {e}")
            
            # 示例4: 解析JSON BLOB
            print("\n4. 解析JSON BLOB:")
            json_blob = reader.read_blob_data(
                table_name="config_data",
                blob_column="json_config",
                where_clause="config_id = :1",
                params=(4001,)
            )
            
            if json_blob:
                try:
                    json_data = reader.parse_json_blob(json_blob)
                    print(f"JSON配置: {json_data}")
                except Exception as e:
                    print(f"JSON解析失败: {e}")
            
            # 示例5: Base64编码
            print("\n5. BLOB转Base64:")
            if file_blob:
                base64_str = reader.blob_to_base64(file_blob[:100])  # 只转换前100字节作为示例
                print(f"Base64编码: {base64_str[:50]}...")
                
    except Exception as e:
        print(f"示例执行失败: {e}")


def example_batch_processing():
    """批量处理示例"""
    print("\n=== 批量处理示例 ===")
    
    CONNECTION_STRING = "localhost:1521/XE"
    USERNAME = "hr"
    PASSWORD = "password"
    
    try:
        with OracleBlobReader(CONNECTION_STRING, USERNAME, PASSWORD) as reader:
            
            # 批量读取多个BLOB
            print("批量处理文档BLOB...")
            
            for doc_id in range(1001, 1006):  # 处理ID 1001-1005的文档
                blob_data = reader.read_blob_data(
                    table_name="documents",
                    blob_column="file_content",
                    where_clause="doc_id = :1",
                    params=(doc_id,)
                )
                
                if blob_data:
                    # 根据BLOB大小决定处理方式
                    info = reader.get_blob_info(blob_data)
                    
                    if info['size_kb'] < 100:  # 小于100KB，可能是文本
                        try:
                            text_content = reader.blob_to_string(blob_data)
                            print(f"文档 {doc_id}: 文本内容 ({info['size_kb']} KB)")
                        except ValueError:
                            # 不是文本，保存为二进制文件
                            reader.save_blob_to_file(blob_data, f"downloads/doc_{doc_id}.bin")
                            print(f"文档 {doc_id}: 二进制文件 ({info['size_kb']} KB)")
                    else:  # 大文件，直接保存
                        reader.save_blob_to_file(blob_data, f"downloads/doc_{doc_id}.bin")
                        print(f"文档 {doc_id}: 大文件 ({info['size_kb']} KB)")
                        
    except Exception as e:
        print(f"批量处理失败: {e}")


def example_error_handling():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===")
    
    # 使用错误的连接信息演示错误处理
    CONNECTION_STRING = "invalid_host:1521/XE"
    USERNAME = "invalid_user"
    PASSWORD = "invalid_password"
    
    try:
        with OracleBlobReader(CONNECTION_STRING, USERNAME, PASSWORD) as reader:
            print("这行不会执行，因为连接会失败")
    except Exception as e:
        print(f"预期的连接错误: {e}")
    
    # 使用正确连接但查询不存在的数据
    CONNECTION_STRING = "localhost:1521/XE"
    USERNAME = "hr"
    PASSWORD = "password"
    
    try:
        with OracleBlobReader(CONNECTION_STRING, USERNAME, PASSWORD) as reader:
            # 查询不存在的记录
            blob_data = reader.read_blob_data(
                table_name="nonexistent_table",
                blob_column="data",
                where_clause="id = :1",
                params=(99999,)
            )
            
            if blob_data is None:
                print("✓ 正确处理了空结果")
            else:
                print("意外获得了数据")
                
    except Exception as e:
        print(f"查询错误: {e}")


def create_sample_data():
    """创建示例数据表的SQL脚本"""
    print("\n=== 创建示例数据表的SQL脚本 ===")
    
    sql_script = """
-- 创建示例表结构
CREATE TABLE documents (
    doc_id NUMBER PRIMARY KEY,
    doc_name VARCHAR2(100),
    file_content BLOB,
    created_date DATE DEFAULT SYSDATE
);

CREATE TABLE text_data (
    text_id NUMBER PRIMARY KEY,
    title VARCHAR2(100),
    content BLOB,
    encoding VARCHAR2(20) DEFAULT 'UTF-8'
);

CREATE TABLE images (
    img_id NUMBER PRIMARY KEY,
    img_name VARCHAR2(100),
    image_data BLOB,
    image_type VARCHAR2(20)
);

CREATE TABLE config_data (
    config_id NUMBER PRIMARY KEY,
    config_name VARCHAR2(100),
    json_config BLOB
);

-- 插入示例数据
INSERT INTO documents (doc_id, doc_name, file_content) 
VALUES (1001, 'sample.pdf', EMPTY_BLOB());

INSERT INTO text_data (text_id, title, content) 
VALUES (2001, 'sample.txt', UTL_RAW.CAST_TO_RAW('这是一个示例文本内容'));

INSERT INTO images (img_id, img_name, image_data) 
VALUES (3001, 'sample.jpg', EMPTY_BLOB());

INSERT INTO config_data (config_id, config_name, json_config) 
VALUES (4001, 'app_config', UTL_RAW.CAST_TO_RAW('{"app_name": "示例应用", "version": "1.0", "debug": true}'));
"""
    
    print(sql_script)


if __name__ == "__main__":
    print("Oracle BLOB读取器使用示例")
    print("=" * 50)
    
    # 运行各种示例
    example_basic_usage()
    example_batch_processing()
    example_error_handling()
    create_sample_data()
    
    print("\n" + "=" * 50)
    print("示例完成！")
    print("\n使用说明:")
    print("1. 修改数据库连接信息")
    print("2. 根据实际表结构调整查询参数")
    print("3. 确保已安装所需依赖: pip install -r requirements.txt")
    print("4. 运行示例: python example_usage.py")
