# -*- coding: utf-8 -*-
"""实验7 任务3：对比无头模式（headless=True）与有头模式（headless=False）。

运行方式：
    python task3_headless_compare.py headless   # 无头模式
    python task3_headless_compare.py headed     # 有头模式（显示浏览器窗口）
"""
import sys
import time

from playwright.sync_api import sync_playwright

URL = "https://www.shanghairanking.cn/rankings/bcur/2026"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "headless"
    headless = mode != "headed"     # headed 时为 False，显示浏览器窗口

    with sync_playwright() as p:
        start = time.perf_counter()
        browser = p.chromium.launch(headless=headless)
        launch_cost = time.perf_counter() - start

        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("table tbody tr", timeout=20000)

        print(f"运行模式：{'无头模式' if headless else '有头模式'}"
              f"（headless={headless}）")
        print(f"浏览器窗口：{'不显示，后台静默运行' if headless else '显示 Chromium 窗口'}")
        print(f"浏览器启动耗时：{launch_cost:.3f} 秒")
        print(f"页面标题：{page.title()}")
        print(f"表格行数：{page.locator('table tbody tr').count()}")
        print("运行结果：页面访问与数据读取成功，程序正常结束")

        if not headless:
            time.sleep(2)       # 有头模式停留 2 秒，便于观察浏览器窗口
        browser.close()


if __name__ == "__main__":
    main()
