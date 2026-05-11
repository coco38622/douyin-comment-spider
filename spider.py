"""爬虫模块 - 只负责抓取数据，不涉及存储"""

from dataclasses import dataclass
from typing import Protocol, Optional
from playwright.sync_api import sync_playwright, Browser, Page


@dataclass
class ReviewItem:
    """评论数据对象"""
    content: str
    time: str

    def to_dict(self) -> dict:
        return {'content': self.content, 'time': self.time}


class DataHandler(Protocol):
    """数据处理器接口 - 爬虫只管抓取，处理逻辑由外部注入"""
    def handle(self, items: list[ReviewItem]) -> None:
        ...


class DouyinSpider:
    """抖音评论爬虫"""

    def __init__(self, cdp_url: str = "http://localhost:9222"):
        self.cdp_url = cdp_url
        self.browser: Optional[Browser] = None

    def crawl(self, handler: DataHandler, batch_size: int = 50):
        """
        爬取评论并通过 handler 处理
        :param handler: 数据处理器（负责存储等）
        :param batch_size: 每多少条触发一次 handler
        """
        with sync_playwright() as p:
            self.browser = p.chromium.connect_over_cdp(self.cdp_url)

            for context in self.browser.contexts:
                for page in context.pages:
                    if "devtools" in page.url:
                        continue

                    self._crawl_page(page, handler, batch_size)

        print(f'爬取完成！')

    def _crawl_page(self, page: Page, handler: DataHandler, batch_size: int):
        """爬取单个页面"""
        num = 0
        prev_count = -1
        stuck_count = 0
        buffer = []

        while True:
            # 滚动到底部
            page.evaluate("""
                () => {
                    const el = document.querySelector('.eRfaxg7R');
                    if (el) el.scrollTop = el.scrollHeight;
                }
            """)
            page.wait_for_timeout(3000)

            # 处理重新加载按钮
            if page.locator("text=重新加载").count() > 0:
                page.locator("text=重新加载").click()
                page.wait_for_timeout(2000)

            # 收集数据
            locs = page.locator("//div[@class='mgNuPdjB BZvFf5vb']").all()
            times = page.locator("//div[@class='Xug6qnCc']").all()

            current_count = len(locs)
            print(f'当前数据量: {current_count}')

            # 智能停止：数量不变且已有数据
            if current_count == prev_count:
                stuck_count += 1
                if stuck_count >= 10 and num > 0:
                    print('数据加载完毕，停止滚动')
                    break
            else:
                stuck_count = 0

            prev_count = current_count

            # 只处理新增的（跳过已爬过的）
            for i in range(num, len(locs)):
                content = locs[i].text_content()
                time_str = times[i].text_content()

                buffer.append(ReviewItem(content=content, time=time_str))
                num += 1
                print(f"第{num}条 | 时间: {time_str} | 内容: {content}")

            # 达到批量大小时处理
            if len(buffer) >= batch_size:
                handler.handle(buffer)
                buffer.clear()

        # 处理剩余数据
        if buffer:
            handler.handle(buffer)

        print(f'本页共爬取 {num} 条数据')


