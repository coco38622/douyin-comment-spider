"""抖音评论爬虫 - 入口文件"""

import sys

from spider import DouyinSpider, ReviewItem
from storage import MongoStorage
from config import Config, DEFAULT_CONFIG


class MongoHandler:
    """MongoDB 存储处理器"""

    def __init__(self, storage: MongoStorage, col_name: str, batch_size: int = 50):
        self.storage = storage
        self.col_name = col_name
        self.batch_size = batch_size
        self.buffer = []

    def handle(self, items: list[ReviewItem]):
        """处理一批评论数据"""
        self.buffer.extend(items)

        if len(self.buffer) >= self.batch_size:
            data = [item.to_dict() for item in self.buffer]
            self.storage.upsert(self.col_name, data)
            self.buffer.clear()
            print(f'已写入 {len(data)} 条到 MongoDB')

    def flush(self):
        """强制写入剩余数据"""
        if self.buffer:
            data = [item.to_dict() for item in self.buffer]
            self.storage.upsert(self.col_name, data)
            count = len(self.buffer)
            self.buffer.clear()
            print(f'写入剩余 {count} 条到 MongoDB')


def run(config: Config = DEFAULT_CONFIG):
    """运行爬虫"""
    # 初始化存储
    mongo = MongoStorage(
        host=config.mongo.host,
        port=config.mongo.port,
        db_name=config.mongo.db_name,
        username=config.mongo.username,
        password=config.mongo.password,
        authSource=config.mongo.authSource,
    )

    # 清空旧数据（可选）
    mongo.clear(config.collection_name)

    # 创建处理器
    handler = MongoHandler(mongo, config.collection_name, config.spider.batch_size)

    # 运行爬虫
    spider = DouyinSpider(cdp_url=config.spider.cdp_url)
    spider.crawl(handler, batch_size=config.spider.batch_size)

    # 确保最后的数据也写入
    handler.flush()

    # 验证
    total = mongo.count(config.collection_name)
    print(f'MongoDB 中共 {total} 条数据')

    mongo.close()


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python main.py <集合名>')
        print('示例: python main.py 商品A评论')
        sys.exit(1)

    collection = sys.argv[1]
    config = Config(
        mongo=DEFAULT_CONFIG.mongo,
        spider=DEFAULT_CONFIG.spider,
        collection_name=collection,
    )
    run(config)