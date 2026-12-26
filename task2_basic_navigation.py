# -*- coding: utf-8 -*-
"""实验7 任务2：启动 Chromium 浏览器并访问网页，练习 Playwright 基本 API。"""
from playwright.sync_api import sync_playwright

URL = "https://www.shanghairanking.cn/rankings/bcur/2026"


def main():
    # 1. 启动浏览器（headless=True 为无头模式，不显示窗口）
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # 2. 新建页面并设置视口大小
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        # 3. 访问网页，wait_until 控制等待到哪个加载阶段
        response = page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("table tbody tr", timeout=20000)

        # 4. 获取常见页面信息
        print("HTTP 状态码：", response.status)
        print("页面标题：", page.title())
        print("当前 URL：", page.url)
        print("一级标题：", page.locator("h1").first.inner_text().strip())
        print("视口尺寸：", page.viewport_size)
        print("页面链接数量：", page.locator("a").count())
        print("表格数据行数：", page.locator("table tbody tr").count())
        first_row = page.locator("table tbody tr").first.inner_text()
        print("表格第一行：", " ".join(first_row.split())[:70])
        browser.close()


if __name__ == "__main__":
    main()
