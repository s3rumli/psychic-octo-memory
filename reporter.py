import os
import pandas as pd
import database


def export_report():
    """Export quotes data to report.xlsx with two sheets."""
    quotes = database.get_all_quotes()
    if not quotes:
        print("No quotes found in database. Run spider.py first.")
        return

    # Sheet 1: raw data
    df = pd.DataFrame(quotes)
    # Reorder columns for readability
    column_order = ["id", "text", "author", "tags", "crawled_at"]
    df = df[[c for c in column_order if c in df.columns]]

    # Sheet 2: summary text
    summary_text = ""
    summary_path = "summary.md"
    if os.path.exists(summary_path):
        with open(summary_path, "r", encoding="utf-8") as f:
            summary_text = f.read().strip()
    else:
        print("Warning: summary.md not found. Summary sheet will be empty.")
        summary_text = "(summary.md not found — run summarizer.py first)"

    output_path = "report.xlsx"
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="原始数据", index=False)

        summary_df = pd.DataFrame({"总结": [summary_text]})
        summary_df.to_excel(writer, sheet_name="AI总结", index=False)

    print(f"Report saved to {output_path}")


if __name__ == "__main__":
    export_report()