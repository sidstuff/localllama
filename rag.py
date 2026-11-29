#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [ "requests", "crawl4ai", "markdowncleaner", "dspy" ]
# ///

import sys
import os
import requests
import asyncio
import io
from contextlib import redirect_stdout
from crawl4ai import AsyncWebCrawler
from markdowncleaner import MarkdownCleaner
import dspy 

async def searx_and_crawl(query):
    async with AsyncWebCrawler() as crawler:
        for url in [ r["url"] for r in requests
            .get("http://localhost:8888/search",
                 params = {"q": query, "format": "json"})
            .json().get("results", [])[:10] ]:
            result = await crawler.arun(url=url)
            if result.success:
                title = result.metadata.get("title", url) if result.metadata else url
                print(f"# {title}")
                print(cleaner.clean_markdown_string(result.markdown[:200]))

async def main():
    urls = searx_and_crawl(sys.argv[1])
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
