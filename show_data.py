# -*- coding: utf-8 -*-
"""查看任务6爬取结果：年度汇总、2026 年前 10 名与省级分布。"""
import pandas as pd

pd.set_option("display.unicode.east_asian_width", True)

DATA = "output/ruanke_2020_2026.csv"
SUMMARY = "output/ruanke_summary.csv"


def main():
    df = pd.read_csv(DATA, encoding="utf-8-sig", dtype={"年份": str, "排名": str})
    summary = pd.read_csv(SUMMARY, encoding="utf-8-sig")
    print("=" * 72)
    print(f"软科中国大学排名（2020—2026）：{len(df)} 条记录，{len(df.columns)} 个字段")
    print("字段：" + "、".join(df.columns))
    print("-" * 72)
    print("各年度高校数量：")
    print(summary.to_string(index=False))

    cols = ["排名", "学校名称", "省市", "类型", "总分"]
    print("\n2026 年排名前 10 名：")
    print(df[df["年份"] == "2026"].head(10)[cols].to_string(index=False))

    print("\n2026 年各省市上榜高校数量前 5：")
    print(df[df["年份"] == "2026"]["省市"].value_counts().head(5).to_string())

    rank500 = int((df["排名"] == "500+").sum())
    tags_null = int(df["办学层次"].isna().sum())
    print(f"\n缺失说明：办学层次为空 {tags_null} 条（非双一流/985/211 高校）；"
          f"排名为“500+”的 {rank500} 条（2025、2026 年第 500 名之后）。")


if __name__ == "__main__":
    main()
