"""MySQL 数据库操作封装"""

import pymysql
import os
from typing import List, Tuple


class MySQLDB:
    """MySQL 数据库操作封装"""

    def __init__(self, host: str, port: int, user: str, password: str,
                 database: str, charset: str = 'utf8mb4'):
        # 密码从环境变量读取（不硬编码）
        if not password:
            password = os.environ.get("MYSQL_PASSWORD", "")
        if not user:
            user = os.environ.get("MYSQL_USER", "root")

        self.config = {
            'host': host,
            'port': port,
            'user': user,
            'password': password,
            'database': database,
            'charset': charset
        }
        self.conn = None
        self.cursor = None

    def _ensure_database(self):
        """库不存在则自动创建"""
        temp_config = self.config.copy()
        temp_config.pop('database')

        conn = pymysql.connect(**temp_config)
        cursor = conn.cursor()

        try:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{self.config['database']}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    def connect(self):
        """建立连接"""
        self._ensure_database()
        self.conn = pymysql.connect(**self.config)
        self.cursor = self.conn.cursor()
        return self

    def close(self):
        """关闭连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

    def __enter__(self):
        return self.connect()

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def execute(self, sql: str, params: tuple = None) -> int:
        """执行SQL"""
        self.connect()
        try:
            if params:
                return self.cursor.execute(sql, params)
            else:
                return self.cursor.execute(sql)
        finally:
            self.close()

    def query(self, sql: str, params: tuple = None) -> List[Tuple]:
        """查询"""
        self.connect()
        try:
            if params:
                self.cursor.execute(sql, params)
            else:
                self.cursor.execute(sql)
            return self.cursor.fetchall()
        finally:
            self.close()

    def insert_one(self, table: str, data: dict) -> int:
        """插入单条"""
        self.connect()
        try:
            fields = ', '.join(data.keys())
            values = ', '.join(['%s'] * len(data))
            sql = f"INSERT INTO {table} ({fields}) VALUES ({values})"
            self.cursor.execute(sql, tuple(data.values()))
            self.conn.commit()
            return self.cursor.lastrowid
        finally:
            self.close()

    def insert_many(self, table: str, data: List[dict]) -> int:
        """批量插入"""
        if not data:
            return 0

        self.connect()
        try:
            fields = ', '.join(data[0].keys())
            values = ', '.join(['%s'] * len(data[0]))
            sql = f"INSERT INTO {table} ({fields}) VALUES ({values})"

            params = [tuple(item.values()) for item in data]
            self.cursor.executemany(sql, params)
            self.conn.commit()
            return self.cursor.rowcount
        except Exception as e:
            self.conn.rollback()
            raise e
        finally:
            self.close()

    def insert_batch(self, sql: str, data: List[Tuple]) -> int:
        """批量插入（原生SQL）"""
        if not data:
            return 0

        self.connect()
        try:
            self.cursor.executemany(sql, data)
            self.conn.commit()
            return self.cursor.rowcount
        except Exception as e:
            self.conn.rollback()
            raise e
        finally:
            self.close()

    def truncate(self, table: str):
        """清空表"""
        self.execute(f"TRUNCATE TABLE {table}")

    def count(self, table: str, where: str = '') -> int:
        """统计数量"""
        sql = f"SELECT COUNT(*) FROM {table}"
        if where:
            sql += f" WHERE {where}"
        result = self.query(sql)
        return result[0][0] if result else 0

