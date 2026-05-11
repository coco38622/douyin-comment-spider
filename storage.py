"""数据库存储模块 - 分离爬虫和数据存储职责"""

from pymongo import MongoClient
from pymongo.errors import PyMongoError
import os
import logging

logging.basicConfig(
    format="%(asctime)s[%(levelname)s]%(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.INFO
)


class MongoStorage:
    """MongoDB 存储"""

    def __init__(self, host: str, port: int = 27017, db_name: str = "spider_db",
                 username: str = None, password: str = None, authSource: str = "admin"):
        # 从环境变量读取凭据（不硬编码）
        username = username or os.environ.get("MONGODB_USERNAME", "admin")
        password = password or os.environ.get("MONGODB_PASSWORD", "")

        # 构建连接参数（有密码才传用户名）
        conn_params = {
            'host': host,
            'port': port,
            'authSource': authSource,
            'connectTimeoutMS': 30000,
            'socketTimeoutMS': 120000,
            'waitQueueTimeoutMS': 30000,
            'maxPoolSize': 20,
            'minPoolSize': 2,
            'maxIdleTimeMS': 60000
        }
        if password:  # 有密码才传认证信息
            conn_params['username'] = username
            conn_params['password'] = password

        try:
            self.client = MongoClient(**conn_params)
            self.db = self.client[db_name]
            logging.info(f"MongoDB 连接成功 | 数据库：{db_name}")
        except PyMongoError as e:
            logging.error(f"MongoDB 连接失败：{str(e)}")

    def insert_one(self, col_name: str, data: dict):
        """插入单条数据"""
        try:
            result = self.db[col_name].insert_one(data)
            logging.info(f"插入成功 | 集合：{col_name} | id：{result.inserted_id}")
            return result.inserted_id
        except PyMongoError as e:
            logging.error(f"插入失败：{str(e)}")
            return None

    def insert_many(self, col_name: str, data: list):
        """批量插入数据"""
        if not data:
            return None
        try:
            result = self.db[col_name].insert_many(data)
            logging.info(f"批量插入成功 | 集合：{col_name} | 数量：{len(result.inserted_ids)}")
            return result.inserted_ids
        except PyMongoError as e:
            logging.error(f"批量插入失败：{str(e)}")
            return None

    def count(self, col_name: str) -> int:
        """统计数量"""
        try:
            return self.db[col_name].count_documents({})
        except PyMongoError as e:
            logging.error(f"统计失败：{str(e)}")
            return 0

    def clear(self, col_name: str):
        """清空集合"""
        try:
            self.db[col_name].delete_many({})
            logging.info(f"清空完成 | 集合：{col_name}")
        except PyMongoError as e:
            logging.error(f"清空失败：{str(e)}")

    def upsert(self, col_name: str, data: list, key: str = 'content'):
        """
        去重插入（根据指定字段去重）
        :param data: [{'content': '...', 'time': '...'}, ...]
        :param key: 去重依据的字段名
        """
        if not data:
            return 0

        count = 0
        for item in data:
            result = self.db[col_name].update_one(
                {key: item[key]},
                {'$setOnInsert': item},
                upsert=True
            )
            if result.upserted_id or result.modified_count == 0:
                count += 1
        logging.info(f"去重插入完成 | 集合：{col_name} | 新增：{count}条")
        return count

    def close(self):
        """关闭连接"""
        if self.client:
            self.client.close()
            logging.info("MongoDB 连接已关闭")


