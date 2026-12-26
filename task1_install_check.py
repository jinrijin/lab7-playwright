# -*- coding: utf-8 -*-
"""实验7 任务1：验证 Playwright 安装、版本与 Chromium 浏览器内核。"""
import os
from importlib.metadata import version

from playwright.sync_api import sync_playwright


def main():
    print("playwright 库版本：", version("playwright"))
    with sync_playwright() as p:
        exe_path = p.chromium.executable_path
        print("Chromium 可执行文件：", exe_path)
        print("可执行文件是否存在：", os.path.exists(exe_path))
        browser = p.chromium.launch(headless=True)
        print("Chromium 浏览器版本：", browser.version)
        print("浏览器已连接：", browser.is_connected())
        browser.close()
        print("Playwright 与 Chromium 安装验证成功！")


if __name__ == "__main__":
    main()
