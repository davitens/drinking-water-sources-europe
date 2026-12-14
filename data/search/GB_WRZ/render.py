#!/usr/bin/env python3
"""Render a JavaScript page in Chromium and print its visible text (plus its links, optionally).

    python data/search/GB_WRZ/render.py <url> [keyword]

Some water-company sites are single-page applications that return an empty shell to curl
(affinitywater.co.uk, for one). This opens the page in the local Chromium, waits for it to settle and
prints the text a reader would see. Nothing is written into the repository.
"""
import asyncio
import re
import sys

from playwright.async_api import async_playwright

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")


async def run(url, kw, wait_ms):
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True, executable_path="/usr/bin/chromium",
                                   args=["--no-sandbox", "--disable-dev-shm-usage"])
        ctx = await b.new_context(user_agent=UA, locale="en-GB", viewport={"width": 1280, "height": 900})
        page = await ctx.new_page()
        r = await page.goto(url, wait_until="domcontentloaded", timeout=90000)
        try:
            await page.wait_for_load_state("networkidle", timeout=30000)
        except Exception:
            pass
        await page.wait_for_timeout(wait_ms)
        text = await page.evaluate("document.body.innerText")
        links = await page.evaluate(
            "Array.from(document.querySelectorAll('a')).map(a=>[a.innerText.trim().slice(0,110), a.href])")
        print("status", r.status if r else None, "title", await page.title())
        if kw and kw.lower() != "links":
            for m in re.finditer(re.escape(kw), text, flags=re.I):
                h = m.start()
                print("...", re.sub(r"\s+", " ", text[max(0, h - 400):h + 600]), "...\n")
        elif kw == "links":
            for t, h in links:
                if h.startswith("http"):
                    print(f"{t}  ->  {h}")
        else:
            print(text)
        await b.close()


asyncio.run(run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None,
                int(sys.argv[3]) if len(sys.argv) > 3 else 3000))
