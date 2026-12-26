# -*- coding: utf-8 -*-
"""实验7 任务6：爬取 2020—2026 软科中国大学排名（Playwright 动态渲染页面）。"""
import csv
import math
import re
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL_TEMPLATE = "https://www.shanghairanking.cn/rankings/bcur/{year}"
YEARS = list(range(2020, 2027))
OUTPUT_CSV = Path("output") / "ruanke_2020_2026.csv"
SUMMARY_CSV = Path("output") / "ruanke_summary.csv"
FIELDS = ["年份", "排名", "学校名称", "英文名称", "办学层次",
          "省市", "类型", "总分", "办学层次分"]

ROW_JS = r"""rows => rows.map(tr => {
    const tds = tr.querySelectorAll('td');
    const clean = s => (s || '').replace(/\s+/g, ' ').trim();
    const txt = el => el ? clean(el.innerText) : '';
    return {
        rank: txt(tds[0]),
        school: txt(tr.querySelector('.name-cn')),
        english: txt(tr.querySelector('.name-en')),
        tags: txt(tr.querySelector('p.tags')),
        province: txt(tds[2]),
        type: txt(tds[3]),
        score: txt(tds[4]),
        level_score: txt(tds[5])
    };
})"""

WAIT_JS = """([next, prev]) => {
    const active = document.querySelector(
        'ul.ant-pagination li.ant-pagination-item-active');
    const rows = document.querySelectorAll('table tbody tr');
    return active && active.innerText.trim() === String(next)
        && rows.length > 0 && (!prev || rows[0].innerText !== prev);
}"""


def wait_for_table(page, page_no, prev_first=None):
    """等待分页控件切到 page_no，且表格首行内容已刷新。"""
    page.wait_for_function(WAIT_JS, arg=[page_no, prev_first], timeout=20000)
    page.wait_for_timeout(150)


def crawl_year(page, year):
    """抓取某一年的全部排名页，返回 (记录列表, 高校总数, 总页数)。"""
    response = page.goto(URL_TEMPLATE.format(year=year),
                         wait_until="domcontentloaded", timeout=60000)
    if response is None or response.status != 200:
        raise RuntimeError(f"{year} 年页面访问失败：{response.status if response else '无响应'}")
    page.wait_for_selector("table tbody tr", timeout=20000)
    wait_for_table(page, 1)

    body_text = page.locator("body").inner_text()
    match = re.search(r"共\s*(\d+)\s*所", body_text)
    total = int(match.group(1)) if match else 0
    total_pages = math.ceil(total / 30)

    records = []
    for page_no in range(1, total_pages + 1):
        if page_no > 1:
            prev_first = page.locator("table tbody tr").first.inner_text()
            # 点击分页栏的“下一页”按钮，等待表格刷新为新一页数据
            page.locator("ul.ant-pagination li.ant-pagination-next").click()
            wait_for_table(page, page_no, prev_first)
        rows = page.locator("table tbody tr").evaluate_all(ROW_JS)
        for row in rows:
            records.append([
                year, row["rank"], row["school"], row["english"], row["tags"],
                row["province"], row["type"], row["score"], row["level_score"],
            ])
    return records, total, total_pages


def main():
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    all_records, summary = [], []
    start = time.perf_counter()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900},
                                      locale="zh-CN")
        page = context.new_page()
        for year in YEARS:
            records, total, pages = crawl_year(page, year)
            all_records.extend(records)
            summary.append([year, total, pages, len(records),
                            records[0][2] if records else ""])
            print(f"[{year}] {total} 所高校，{pages} 页，抓取 {len(records)} 条"
                  f"（第1名：{records[0][2] if records else '-'}，"
                  f"末位：{records[-1][2] if records else '-'}）")
        browser.close()

    elapsed = time.perf_counter() - start
    with open(OUTPUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        writer.writerows(all_records)
    with open(SUMMARY_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["年份", "高校数量", "页数", "实际抓取条数", "第1名"])
        writer.writerows(summary)

    print(f"\n爬取完成：共 {len(all_records)} 条记录，耗时 {elapsed:.1f} 秒")
    print("结果数据：", OUTPUT_CSV)
    print("年度汇总：", SUMMARY_CSV)
    print("\n2026 年前 5 名预览：")
    for r in [x for x in all_records if x[0] == 2026][:5]:
        print(f"  {r[1]:>2}  {r[2]}  {r[3]}")


if __name__ == "__main__":
    main()
