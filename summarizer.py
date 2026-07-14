import os
from openai import OpenAI
from dotenv import load_dotenv
import database

load_dotenv()


def build_prompt(quotes: list[dict]) -> str:
    """Build a prompt string from all scraped quotes."""
    lines = []
    for q in quotes:
        lines.append(f'- "{q["text"]}" — {q["author"]} [tags: {q["tags"]}]')
    quotes_text = "\n".join(lines)

    prompt = f"""以下是从 quotes.toscrape.com 抓取到的一批名言数据，共 {len(quotes)} 条：

{quotes_text}

请用中文对以上内容进行总结，包含以下三个方面：
1. 这批名言的整体主题是什么？（例如爱情、励志、人生哲理等）
2. 出现次数最多的作者是谁？
3. 你认为最值得关注的几句话是什么？为什么？

请用流畅的段落形式输出总结，不要用列表或分点。"""
    return prompt


def summarize():
    """Read all quotes from DB, send to DeepSeek API, and save summary."""
    quotes = database.get_all_quotes()
    if not quotes:
        print("No quotes found in database. Run spider.py first.")
        return

    print(f"Loaded {len(quotes)} quotes from database.")

    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key or api_key == "sk-your-deepseek-api-key-here":
        print("Error: DEEPSEEK_API_KEY is not set or is still the placeholder value.")
        print("Please update the .env file with your actual DeepSeek API key.")
        return

    client = OpenAI(
        base_url="https://api.deepseek.com",
        api_key=api_key,
    )

    prompt = build_prompt(quotes)

    print("Sending request to DeepSeek API...")
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=2000,
        )
        summary = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error calling DeepSeek API: {e}")
        return

    with open("summary.md", "w", encoding="utf-8") as f:
        f.write(summary + "\n")

    print("Summary saved to summary.md")


if __name__ == "__main__":
    summarize()