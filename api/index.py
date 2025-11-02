from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from crawl4ai import AsyncWebCrawler, CrawlResult
from crawl4ai.extraction_strategy import DefaultExtractionStrategy
from crawl4ai.async_configs import CrawlerRunConfig

app = FastAPI()

class CrawlReq(BaseModel):
    url: str
    markdown: bool = True
    timeout: int = 30  # seconds (serverless budget is limited)

@app.get("/health")
async def health():
    return {"ok": True}

@app.post("/crawl")
async def crawl(req: CrawlReq):
    # IMPORTANT: no headless browser in Vercel functions
    run_cfg = CrawlerRunConfig(
        extraction_strategy=DefaultExtractionStrategy(),
        markdown=req.markdown,
        browser_type=None,             # <— this keeps it serverless-friendly
        request_timeout=req.timeout
    )
    try:
        async with AsyncWebCrawler() as crawler:
            result: CrawlResult = await crawler.arun(url=req.url, config=run_cfg)
        return {
            "url": req.url,
            "markdown": getattr(result, "markdown", ""),
            "cleaned_text": getattr(result, "cleaned_text", ""),
            "meta": {
                "status": getattr(result, "status_code", None),
                "title": getattr(result, "title", None),
                "language": getattr(result, "language", None),
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
