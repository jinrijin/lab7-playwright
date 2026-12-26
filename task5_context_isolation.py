# -*- coding: utf-8 -*-
"""实验7 任务5：浏览器上下文（BrowserContext）隔离机制实践。"""
from playwright.sync_api import sync_playwright

URL = "https://www.shanghairanking.cn/rankings/bcur/2026"


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # 创建两个相互独立的浏览器上下文（类似两个互不共享的隐身会话）
        context1 = browser.new_context()
        context2 = browser.new_context()
        page1 = context1.new_page()
        page2 = context2.new_page()
        page1.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page2.goto(URL, wait_until="domcontentloaded", timeout=60000)

        # 只在上下文 1 中写入一个自定义 Cookie
        context1.add_cookies([{
            "name": "student",
            "value": "qujiaxin",
            "domain": "www.shanghairanking.cn",
            "path": "/",
        }])

        cookies1 = {c["name"]: c["value"] for c in context1.cookies()}
        cookies2 = {c["name"]: c["value"] for c in context2.cookies()}
        doc1 = page1.evaluate("document.cookie")
        doc2 = page2.evaluate("document.cookie")
        print(f"上下文1的 Cookie（共 {len(cookies1)} 个，含站点统计 Cookie）："
              f"student = {cookies1.get('student')}")
        print(f"上下文2的 Cookie（共 {len(cookies2)} 个，含站点统计 Cookie）："
              f"student = {cookies2.get('student')}")
        print("上下文1 document.cookie 含 student=qujiaxin：",
              "student=qujiaxin" in doc1)
        print("上下文2 document.cookie 含 student=qujiaxin：",
              "student=qujiaxin" in doc2)

        # 再在上下文 2 中写入同名 Cookie，验证两个上下文互不影响
        context2.add_cookies([{
            "name": "student", "value": "other_user",
            "domain": "www.shanghairanking.cn", "path": "/",
        }])
        print("重新读取上下文1的 student =",
              {c["name"]: c["value"] for c in context1.cookies()}.get("student"))
        print("重新读取上下文2的 student =",
              {c["name"]: c["value"] for c in context2.cookies()}.get("student"))
        print("结论：上下文2读取不到上下文1写入的 Cookie，两个上下文完全隔离。")
        browser.close()


if __name__ == "__main__":
    main()
