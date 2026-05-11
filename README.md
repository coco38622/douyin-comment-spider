# 抖音商品评论爬虫

通过 Chrome DevTools Protocol (CDP) 连接浏览器，自动滚动加载抖音视频评论并存入 MongoDB。

## 功能

- 连接已打开的浏览器，无需模拟登录
- 自动滚动加载全部评论
- 按内容去重，避免重复入库
- 批量写入 MongoDB，性能友好
- 智能停止（连续无新数据自动结束）

## 环境要求

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) 包管理器
- MongoDB
- Chrome / Edge 浏览器

## 安装

```bash
git clone https://github.com/your-username/douyin-comment-spider.git
cd douyin-comment-spider

# 安装依赖
uv sync

# 安装 Playwright 浏览器驱动（如果需要）
uv run playwright install chromium
```

## 配置

复制环境变量模板并填入真实值：

```bash
cp .env.example .env
```

编辑 `.env`：

```env
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DB=spider_db
MONGODB_USERNAME=admin
MONGODB_PASSWORD=your_password_here
MONGODB_AUTHSOURCE=admin

SPIDER_CDP_URL=http://localhost:9222
SPIDER_BATCH_SIZE=50
```

## 使用

### 1. 启动浏览器（开启远程调试）

```bash
# Windows
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222

# macOS
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222

# Linux
google-chrome --remote-debugging-port=9222
```

### 2. 打开目标页面

在浏览器中打开抖音视频页面，展开评论区。

### 3. 运行爬虫

```bash
uv run python main.py
```

## 项目结构

```
├── main.py          # 入口，组装爬虫和存储
├── spider.py        # 爬虫核心，CDP 连接 + 页面滚动
├── storage.py       # MongoDB 存储封装
├── mysql.py         # MySQL 存储封装（备用）
├── config.py        # 配置管理（从 .env 加载）
├── .env.example     # 环境变量模板
├── pyproject.toml   # 项目依赖
└── uv.lock          # 锁定依赖版本
```

## License

[MIT](LICENSE)
