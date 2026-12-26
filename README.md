# lab7-playwright

大数据采集与处理 · 实践7「Playwright 实践（一）—— 基础操作」实验代码与结果数据。

使用 **Playwright（同步 API `sync_playwright`）** 驱动 Chromium 浏览器，完成安装验证、页面访问、
无头/有头模式对比、页面截图与信息获取、浏览器上下文隔离，以及 **2020—2026 软科中国大学排名** 数据采集。

## 目录结构

```
lab7-playwright/
├── README.md
├── requirements.txt                       依赖清单（playwright==1.66.1）
├── .gitignore
├── task1_install_check.py                 任务1：验证 Playwright 与 Chromium 安装、版本
├── task2_basic_navigation.py              任务2：启动浏览器访问软科排名页，练习基本 API
├── task3_headless_compare.py              任务3：无头模式与有头模式运行对比
├── task4_screenshot_info.py               任务4：整页截图、元素截图与页面信息获取
├── task5_context_isolation.py             任务5：两个 BrowserContext 的 Cookie 隔离验证
├── task6_ruanke_2020_2026.py              任务6：爬取 2020—2026 软科中国大学排名
├── show_data.py                           查看结果数据（年度汇总、前 10 名等）
├── output/
│   ├── ruanke_2020_2026.csv               结果数据：4102 条排名记录（9 个字段）
│   ├── ruanke_summary.csv                 结果数据：各年度高校数/页数/抓取条数汇总
│   └── screenshots/
│       ├── ruanke_2026_full.png           任务4：整页截图（1440×4145）
│       └── ruanke_2026_table.png          任务4：排名表格元素截图（847×3261）
└── docs/screenshots/                      报告用代码与运行结果截图（11 张）
```

## 环境要求

- Windows 11，Python 3.13.9（Anaconda）
- playwright 1.66.1
- Chromium 161.0.8219.4（`playwright install chromium` 下载）

```bash
pip install -r requirements.txt
playwright --version          # Version 1.66.1
playwright install chromium   # 下载 Chromium / FFmpeg / Headless Shell
```

> 如果默认 CDN 下载很慢，可设置镜像后再执行：
> `set PLAYWRIGHT_DOWNLOAD_HOST=https://cdn.npmmirror.com/binaries/playwright`
> 本实验即通过该镜像完成了 Chromium 161.0.8219.4 的下载。

## 快速开始

以下命令均在 `lab7-playwright` 目录下执行：

```bash
python task1_install_check.py                    # 任务1：安装与版本验证
python task2_basic_navigation.py                 # 任务2：启动浏览器与页面访问
python task3_headless_compare.py headless        # 任务3：无头模式
python task3_headless_compare.py headed          # 任务3：有头模式
python task4_screenshot_info.py                  # 任务4：截图与页面信息
python task5_context_isolation.py                # 任务5：上下文隔离
python task6_ruanke_2020_2026.py                 # 任务6：爬取 2020—2026 排名
python show_data.py                              # 查看结果数据
```

## 任务1：Playwright 安装与 Chromium 内核

- `pip show playwright` → Version **1.66.1**
- `playwright install chromium` 下载 Chrome for Testing **161.0.8219.4**（playwright chromium v1260）、
  FFmpeg 1013、Chrome Headless Shell 1260、Winldd 1007
- 验证结果：可执行文件 `C:\Users\Lenovo\AppData\Local\ms-playwright\chromium-1260\chrome-win64\chrome.exe`
  存在，`browser.version = 161.0.8219.4`，`browser.is_connected() = True`

## 任务2：启动浏览器与页面访问

目标页面：<https://www.shanghairanking.cn/rankings/bcur/2026>

使用 `sync_playwright()` → `p.chromium.launch(headless=True)` → `browser.new_page(viewport=...)`
→ `page.goto(url, wait_until="domcontentloaded")` → `page.wait_for_selector("table tbody tr")`。

运行结果：HTTP 状态码 200，页面标题「【软科排名】2026年最新软科中国大学排名|中国最好大学排名」，
一级标题「2026中国大学排名」，视口 1440×900，页面链接 48 个，表格数据行 30 行，
第一行「1 清华大学 Tsinghua University 双一流/985/211 北京 综合 1087.1 36.2」。

## 任务3：无头模式与有头模式对比

| 模式 | headless | 浏览器窗口 | 启动耗时 | 运行结果 |
| --- | --- | --- | ---: | --- |
| 无头模式 | `True` | 不显示，后台运行 | 0.390 s | 正常获取标题与 30 行数据 |
| 有头模式 | `False` | 显示 Chromium 窗口 | 1.648 s | 正常获取标题与 30 行数据 |

无头模式启动更快、占用资源少，适合服务器端自动化与批量采集；有头模式便于观察操作过程、调试和定位问题。
（启动耗时随机器状态略有波动。）

## 任务4：截图与页面信息获取

- 页面标题、URL、HTML 源码长度 557349 字符、一级标题、meta 描述、表格 30 行
- 整页截图 `output/screenshots/ruanke_2026_full.png`（1440×4145，1059 KB）
- 表格元素截图 `output/screenshots/ruanke_2026_table.png`（847×3261，422 KB）

## 任务5：浏览器上下文隔离

`browser.new_context()` 创建两个独立上下文，在上下文1中写入 Cookie `student=qujiaxin`：

- 上下文1：`student = qujiaxin`，`document.cookie` 含 `student=qujiaxin`
- 上下文2：`student = None`，`document.cookie` 不含 `student=qujiaxin`
- 再在上下文2写入同名 `student=other_user` 后：上下文1 仍为 `qujiaxin`，上下文2 为 `other_user`
- 结论：不同 BrowserContext 的 Cookie、本地存储等完全隔离，互不影响

## 任务6：爬取 2020—2026 软科中国大学排名

- 目标页面：`https://www.shanghairanking.cn/rankings/bcur/{year}`，年份 2020—2026
- 采集方式：Playwright 启动 Chromium，等待 `table tbody tr` 渲染；用 `evaluate_all` 提取表格行，
  通过分页栏「下一页」按钮逐页点击并等待激活页号与首行内容刷新，直到抓完该年度全部页面
- 字段：`年份、排名、学校名称、英文名称、办学层次、省市、类型、总分、办学层次分`
- 结果文件：`output/ruanke_2020_2026.csv`（**4102 条**）、`output/ruanke_summary.csv`

| 年份 | 高校数量 | 页数 | 抓取条数 | 第 1 名 | 末位高校 |
| --- | ---: | ---: | ---: | --- | --- |
| 2020 | 567 | 19 | 567 | 清华大学 | 首钢工学院 |
| 2021 | 582 | 20 | 582 | 清华大学 | 太原学院 |
| 2022 | 590 | 20 | 590 | 清华大学 | 新疆政法学院 |
| 2023 | 590 | 20 | 590 | 清华大学 | 新疆政法学院 |
| 2024 | 594 | 20 | 594 | 清华大学 | 山西科技学院 |
| 2025 | 589 | 20 | 589 | 清华大学 | 郑州师范学院 |
| 2026 | 590 | 20 | 590 | 清华大学 | 郑州师范学院 |
| 合计 | 4102 | 139 | 4102 | — | — |

2026 年前 10 名：清华大学、北京大学、浙江大学、上海交通大学、复旦大学、南京大学、
中国科学技术大学、武汉大学、华中科技大学、西安交通大学。2026 年上榜高校最多的 5 个省市：
江苏 39、山东 33、河南 31、北京 27、河北 27。

数据说明：

1. 2025、2026 年页面将第 500 名之后的高校统一显示为排名“500+”（共 179 条），其“总分”列为空；
2. “办学层次”只对双一流/985/211 等高校标注，其余为空（3328 条）；“办学层次分”仅部分高校有数值（空值 3402 条）；
3. 学校名称相同但排名相同的记录属于并列排名，CSV 未做去重，保持页面原始顺序。

## 结果截图

![任务1 安装与版本验证](docs/screenshots/01_task1_install_verify.png)

![任务2 代码](docs/screenshots/02_task2_code.png)

![任务2 运行结果](docs/screenshots/03_task2_run.png)

![任务3 无头/有头对比](docs/screenshots/04_task3_compare_run.png)

![任务4 运行输出](docs/screenshots/05_task4_run.png)

![任务5 代码](docs/screenshots/07_task5_code.png)

![任务5 运行结果](docs/screenshots/08_task5_run.png)

![任务6 核心代码节选](docs/screenshots/09_task6_code.png)

![任务6 运行结果](docs/screenshots/10_task6_run.png)

![任务6 结果数据预览](docs/screenshots/11_task6_data_preview.png)

## 说明

- 所有页面访问均面向公开的教学演示页面，设置了合理的等待时间，未做高频请求；
- 代码、CSV 结果与截图均为本人实际运行所得，数据仅用于课程实验。
