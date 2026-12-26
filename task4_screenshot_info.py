# -*- coding: utf-8 -*-
"""实验7 任务4：整页截图、元素截图与页面信息获取。"""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "https://www.shanghairanking.cn/rankings/bcur/2026"
OUT_DIR = Path("output") / "screenshots"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    full_path = OUT_DIR / "ruanke_2026_full.png"
    table_path = OUT_DIR / "ruanke_2026_table.png"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        response = page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("table tbody tr", timeout=20000)
        page.wait_for_timeout(2500)          # 等待动态内容与图片渲染完成

        # 1. 获取页面信息
        html = page.content()
        print("HTTP 状态码：", response.status)
        print("页面标题：", page.title())
        print("页面 URL：", page.url)
        print("HTML 源码长度：", len(html), "个字符")
        print("页面一级标题：", page.locator("h1").first.inner_text().strip())
        desc = page.locator('meta[name="description"]').get_attribute("content")
        print("meta 描述：", (desc or "")[:46] + "……")
        print("表格数据行数：", page.locator("table tbody tr").count())

        # 2. 整页截图（full_page=True 截取整个网页，不只当前视口）
        page.screenshot(path=str(full_path), full_page=True)
        # 3. 元素截图（只截取排名表格区域）
        page.locator("table").first.screenshot(path=str(table_path))
        browser.close()

    print("整页截图：", full_path, f"（{os.path.getsize(full_path) // 1024} KB）")
    print("元素截图：", table_path, f"（{os.path.getsize(table_path) // 1024} KB）")


if __name__ == "__main__":
    main()
