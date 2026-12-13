# System Architecture & Closed-Loop Growth Guide

## 1. Ingestion & Company Brain (`src/content_engine/ingestion/`)
- **Media Ingestor**: Converts webinars, live events, and company video recordings into clean timestamped chunks.
- **Web Researcher & Customer Stories**: Pulls market context and verified customer proof.
- **Company Brain (RAG)**: Stores product features, services, pricing/positioning rules, and brand voice guidelines.

## 2. Cascading Waterfall (`src/content_engine/workflow.py`)
1. **Master eBook**: Synthesizes all sources + Company Brain into a deep pillar asset.
2. **B2B Case Study**: Extracts customer challenge, solution, features used, verified ROI metrics, and executive quote from the eBook + Company Brain.
3. **AEO + SEO Intelligence Step (`src/content_engine/seo_aeo/`)**:
   - **SEMrush API (`semrush_client.py`)**: Pulls primary/secondary SEO keywords, search volume, and keyword difficulty.
   - **Multi-LLM Citation Analyzer (`llm_citation_analyzer.py`)**: Queries ChatGPT, Gemini, Claude, and Google AI Overviews for those keywords, extracts which pages are cited and *why* (concise 40-60 word answer blocks, comparison tables, original stats, FAQ schema), and researches those cited pages.
4. **AEO + SEO Blog Agent (`agents/blog_agent.py`)**: Converts the Case Study + AEO Intelligence Brief into a blog engineered to rank in Google Search, AI Overviews, ChatGPT, Gemini, and Claude.

## 3. Post-Publish Analytics & n8n Feedback Loop (`src/content_engine/analytics/` & `n8n/`)
- **Weekly Tracking (`ga4_gsc_tracker.py`)**: Pulls GA4 (`bounce_rate`, `avg_time_on_page_sec`, `pageviews`) and GSC (`impressions`, `clicks`, `ctr`, `avg_position`) for published eBook landing pages, Case Studies, and Blogs.
- **Monthly n8n + LLM Optimizer (`performance_optimizer.py` + `n8n/monthly_ga4_gsc_optimizer.json`)**:
  - Diagnoses *why* a page is underperforming (e.g., high impressions + low CTR -> title/meta mismatch; high bounce rate + low dwell time -> weak hook or missing above-the-fold direct answer; dropping rank -> missing AEO entity depth).
  - Triggers a monthly Slack/Email message via n8n with concrete page edits and optionally re-triggers the Content Engine to refresh the page.
