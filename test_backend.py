#!/usr/bin/env python3
"""
后端连接测试脚本
"""

import os
import sys
from dotenv import load_dotenv

# 添加backend目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_database_connection():
    """测试数据库连接"""
    try:
        from app.database import engine

        # 测试连接
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            print("✅ 数据库连接成功")
            return True

    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False

def test_models():
    """测试模型导入"""
    try:
        from app import models
        print("✅ 模型导入成功")
        return True
    except Exception as e:
        print(f"❌ 模型导入失败: {e}")
        return False

def main():
    print("========================================")
    print("    🔧 Songlen 后端测试")
    print("========================================")
    print()

    load_dotenv()

    print("🔍 测试环境变量...")
    db_url = f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
    print(f"数据库URL: {db_url}")
    print()

    success = True

    if not test_models():
        success = False

    if not test_database_connection():
        success = False

    print()
    if success:
        print("✅ 所有测试通过！")
        return 0
    else:
        print("❌ 部分测试失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())
