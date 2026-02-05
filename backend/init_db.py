#!/usr/bin/env python3
"""
数据库初始化脚本
创建表结构并插入默认数据
"""

from app.database import engine, SessionLocal
from app.models import Base, Playlist
from sqlalchemy.orm import Session

def init_database():
    """初始化数据库"""
    print("🔧 初始化数据库...")

    # 创建所有表
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库表创建完成")

    # 检查是否已有默认歌单
    db: Session = SessionLocal()
    try:
        existing_playlist = db.query(Playlist).filter(Playlist.is_default == True).first()
        if not existing_playlist:
            # 创建默认歌单
            default_playlist = Playlist(name="默认歌单", is_default=True)
            db.add(default_playlist)
            db.commit()
            print("✅ 默认歌单创建完成")
        else:
            print("✅ 默认歌单已存在")
    finally:
        db.close()

    print("🎉 数据库初始化完成！")

if __name__ == "__main__":
    init_database()
