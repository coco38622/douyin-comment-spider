"""配置管理"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class MongoConfig:
    host: str
    port: int = 27017
    db_name: str = "spider_db"
    username: str = ""
    password: str = ""
    authSource: str = "admin"


@dataclass
class SpiderConfig:
    cdp_url: str = "http://localhost:9222"
    batch_size: int = 50


@dataclass
class Config:
    mongo: MongoConfig
    spider: SpiderConfig
    collection_name: str = "reviews"


def _get_env(key: str, default: str = "") -> str:
    """安全读取环境变量"""
    return os.environ.get(key, default)


def load_mongo_config_from_env() -> MongoConfig:
    """从环境变量加载 MongoDB 配置"""
    return MongoConfig(
        host=_get_env("MONGODB_HOST", "localhost"),
        port=int(_get_env("MONGODB_PORT", "27017")),
        db_name=_get_env("MONGODB_DB", "spider_db"),
        username=_get_env("MONGODB_USERNAME", "admin"),
        password=_get_env("MONGODB_PASSWORD", ""),
        authSource=_get_env("MONGODB_AUTHSOURCE", "admin"),
    )


def load_spider_config_from_env() -> SpiderConfig:
    """从环境变量加载爬虫配置"""
    return SpiderConfig(
        cdp_url=_get_env("SPIDER_CDP_URL", "http://localhost:9222"),
        batch_size=int(_get_env("SPIDER_BATCH_SIZE", "50")),
    )


DEFAULT_CONFIG = Config(
    mongo=load_mongo_config_from_env(),
    spider=load_spider_config_from_env(),
)
