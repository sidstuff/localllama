#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "requests>=2.31",
# ]
# ///

import dspy
import os
from typing import List
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from langchain_community.utilities import SearxSearchWrapper

lm=dspy.LM("openai/inkling-2-mini", api_base="http://dietpi:9931/v1", api_key="", model_type='chat', cache=False)
dspy.settings.configure(lm=lm, track_usage=True)

number_of_search_results = 1

class QuerySignature(dspy.Signature):
    query : str = dspy.InputField(desc="User query")
    summaries : List[str] = dspy.InputField(desc="A list of markdowns based generated from websites")
    answer : str = dspy.OutputField(desc="Answer to the user query based on the summaries provided.")


query = input("Query: ")
search_module = SearxSearchWrapper(searx_host="http://localhost:8888/")
results = search_module.results(query=query, num_results=number_of_search_results)

answer_query = dspy.ChainOfThought(QuerySignature)

import os
import requests
import asyncio
from dotenv import load_dotenv
from crawl4ai import AsyncWebCrawler

load_dotenv()
SEARXNG_URL = os.getenv("SEARXNG_URL", "http://localhost:8080")

def get_urls_from_searxng(query):
    params = {"q": query, "format": "json"}
    response = requests.get(f"{SEARXNG_URL}/search", params=params, timeout=10)
    data = response.json()
    return [r["url"] for r in data.get("results", [])[:3]]

async def crawl_and_print(urls):
    async with AsyncWebCrawler() as crawler:
        for url in urls:
            result = await crawler.arun(url=url)
            if result.success:
                title = result.metadata.get("title", url) if result.metadata else url
                print(f"Title: {title}")
                print(f"Content: {result.markdown[:200]}...")

async def main():
    query = input("検索キーワード: ")
    urls = get_urls_from_searxng(query)
    if urls:
        await crawl_and_print(urls)

if __name__ == "__main__":
    asyncio.run(main())
