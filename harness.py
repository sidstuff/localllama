#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [ "requests", "crawl4ai", "markdowncleaner", "dspy[deno]" ]
# ///

import os
import requests
import asyncio
import io
from crawl4ai import AsyncWebCrawler
from markdowncleaner import MarkdownCleaner
async def search_and_crawl(query: str) -> list[str]
   """Search the web with a given string and crawl the top results,
   returning their markdown-formatted contents as a list of strings."""
   SEARXNG_URL = os.getenv("SEARXNG_URL", "http://localhost:8888")
   response = requests.get(f"{SEARXNG_URL}/search", params = {"q": query, "format": "json"})
   response.raise_for_status()
   cleaner = MarkdownCleaner()
   results = []
   async with AsyncWebCrawler() as crawler:
      for r in response.json().get("results", [])[:10]:
         result = await crawler.arun(url = r["url"])
         if result.success:
            results.append(cleaner.clean_markdown_string(result.markdown))
   if results: return results
   else raise Error("No results available.")

import dspy
async def main():
   workdir = sys.argv[1]
   if not os.path.exists(workdir):
      raise FileNotFoundError(f"Path not found: {workdir}")
   if not os.path.isdir(workdir):
      raise NotADirectoryError(f"Path is a file, not a directory: {workdir}")
   query = sys.argv[2][:128_000]
   if not query:
      raise ValueError("Prompt cannot be empty")
   API_LLM = os.getenv("API_LLM", "qwen4-35b-a3b")
   API_URL = os.getenv("API_URL", "http://dietpi:9931")
   API_KEY = os.getenv("API_KEY", "")
   dspy.settings.configure(
      dspy.LM(f"openai/{API_LLM}", api_base = f"{API_URL}/v1", api_key = API_KEY,
         max_tokens = 64_000, model_type = 'chat'))
   cwd = os.getcwd()
   interpreter_factory = partial(dspy.PythonInterpreter, enable_read_paths = [cwd])
   harness = dspy.RLM("workdir, question -> answer", max_output_chars = 320_000,
      interpreter_factory = interpreter_factory, tools = [search_and_crawl])
   result = await harness.acall(workdir = cwd, question = prompt)
   print(result.answer)

if __name__ == "__main__":
    asyncio.run(main())
