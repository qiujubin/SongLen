#!/usr/bin/env python3
"""
数据库初始化脚本
用于创建PostgreSQL数据库和表结构
"""

import os
import sys
from dotenv import load_dotenv
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# 添加backend目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def create_database():
    """创建数据库（如果不存在）"""
    load_dotenv()

    POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "123456")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "SongLen")

    try:
        # 连接到默认的postgres数据库
        conn = psycopg2.connect(
            host=POSTGRES_HOST,
            port=POSTGRES_PORT,
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD,
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # 检查数据库是否存在
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{POSTGRES_DB}'")
        exists = cursor.fetchone()

        if not exists:
            print(f"🗄️  创建数据库 {POSTGRES_DB}...")
            cursor.execute(f'CREATE DATABASE "{POSTGRES_DB}"')
            print(f"✅ 数据库 {POSTGRES_DB} 创建成功")
        else:
            print(f"✅ 数据库 {POSTGRES_DB} 已存在，跳过创建")

        cursor.close()
        conn.close()

    except psycopg2.Error as e:
        print(f"❌ 数据库连接失败: {e}")
        print("请确保PostgreSQL服务正在运行，并检查连接配置")
        return False

    return True

def create_tables():
    """创建数据表"""
    try:
        from app.database import engine
        from app.models import Base
        from sqlalchemy import inspect

        # 检查表是否已存在
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()

        # 获取模型中定义的表名
        model_tables = [table.name for table in Base.metadata.tables.values()]

        # 检查是否所有表都已存在
        missing_tables = [table for table in model_tables if table not in existing_tables]

        if not missing_tables:
            print("✅ 数据表已存在，跳过创建")
            return True

        print(f"🔧 创建缺失的数据表: {', '.join(missing_tables)}")
        Base.metadata.create_all(bind=engine)
        print("✅ 数据表创建成功")
        return True

    except Exception as e:
        print(f"❌ 创建数据表失败: {e}")
        return False

def create_default_playlist():
    """创建默认播放列表（如果不存在）"""
    try:
        from app.database import engine, SessionLocal
        from app.models import Playlist

        db = SessionLocal()

        # 检查是否已有默认播放列表
        default_playlist = db.query(Playlist).filter(Playlist.is_default == True).first()

        if not default_playlist:
            # 检查是否有任何播放列表
            existing_playlists = db.query(Playlist).all()

            if existing_playlists:
                # 如果有播放列表但没有默认的，将第一个设为默认
                first_playlist = existing_playlists[0]
                first_playlist.is_default = True
                print(f"✅ 将播放列表 '{first_playlist.name}' 设为默认播放列表")
            else:
                # 如果没有任何播放列表，创建默认播放列表
                default_playlist = Playlist(name="默认歌单", is_default=True)
                db.add(default_playlist)
                print("✅ 创建默认播放列表: 默认歌单")

            db.commit()
        else:
            print(f"✅ 默认播放列表已存在: {default_playlist.name}")

        db.close()
        return True

    except Exception as e:
        print(f"❌ 创建默认播放列表失败: {e}")
        return False

def main():
    print("========================================")
    print("    Database Initialization")
    print("========================================")
    print()

    # 创建数据库
    if not create_database():
        return 1

    # 创建表
    if not create_tables():
        return 1

    # 创建默认播放列表
    if not create_default_playlist():
        return 1

    print()
    print("✅ 数据库初始化完成！")
    return 0

if __name__ == "__main__":
    sys.exit(main())
