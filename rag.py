#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "requests>=2",
#     "crawl4ai",
#     "markdowncleaner",
#     "dspy"
# ]
# ///

import os
import requests
import asyncio
import io
from contextlib import redirect_stdout
from crawl4ai import AsyncWebCrawler
from markdowncleaner import MarkdownCleaner
import dspy

def get_urls_from_searxng(query):
    params = {"q": query, "format": "json"}
    response = requests.get(f"http://localhost:8888/search", params=params, timeout=10)
    data = response.json()
    return [r["url"] for r in data.get("results", [])[:3]]

async def crawl_and_print(urls):
    async with AsyncWebCrawler() as crawler:
        for url in urls:
            result = await crawler.arun(url=url)
            if result.success:
                title = result.metadata.get("title", url) if result.metadata else url
                print(f"# {title}")
                print(f"{cleaner.clean_markdown_string(result.markdown[:200])}...")

async def main():
    urls = get_urls_from_searxng(query)
    if urls:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            await crawl_and_print(urls)
        if buffer:
            dspy.settings.configure(
                dspy.LM("openai/inkling-2-mini",
                    api_base="http://dietpi:9931/v1",
                    api_key="", model_type='chat', cache=False))
            rlm = dspy.RLM("context, query -> answer", max_output_chars=100_000)
            result = rlm(context=buffer.getvalue(), query=sys.stdin.read())
            print(result.answer)

if __name__ == "__main__":
    asyncio.run(main())
