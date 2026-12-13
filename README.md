# Multi-Source AI Content Engine (eBook → Case Study → AEO/SEO Blog + GA4/GSC Growth Loop)

An open-source, closed-loop AI content engine that ingests **webinars, events, recorded videos, web research, customer success stories, and your Company Brain (features, services, brand voice)** to generate market-ready assets, optimize blogs for **SEO + AEO (Answer Engine Optimization across ChatGPT, Gemini, Claude, and Google AI Overviews)**, and continuously improve published pages via **GA4 + Google Search Console + n8n**.

## End-to-End System Architecture

```mermaid
flowchart TB
    subgraph S1["1. Multi-Source Ingestion & Company Brain"]
        V["Webinars, Events & Videos\n(Whisper / Multimodal STT)"]
        W["Web Research & Customer Stories"]
        B["Company Brain\n(Features, Services, Brand Voice)"]
        VS[("Unified RAG Vector Store\n(ChromaDB)")]
        V --> VS
        W --> VS
        B --> VS
    end

    subgraph S2["2. Cascading Waterfall (LangGraph)"]
        E["Stage 1: Master eBook"]
        CS["Stage 2: B2B Case Study"]
        QA{"Brand & Fact\nQA Gate"}
        VS --> E --> QA --> CS
        VS -. "Customer Proof" .-> CS
    end

    subgraph S3["3. SEO + AEO Intelligence Engine"]
        SEM["SEMrush API\n(Keywords, Volume, Intent)"]
        LLM["Multi-LLM Answer Probe\n(ChatGPT, Gemini, Claude, AI Overviews)"]
        GAP["Citation & Gap Analyzer\n(Why LLMs cite winning pages)"]
        SEM --> LLM --> GAP
    end

    subgraph S4["4. AEO/SEO Blog & Publishing"]
        BL["Stage 3: AEO + SEO Blog Agent\n(Direct Answers, FAQ Schema, Citations)"]
        PUB["Market-Ready Export & CMS Publish\n(eBook + Case Study + Blog)"]
        CS --> BL
        GAP --> BL
        BL --> PUB
    end

    subgraph S5["5. Post-Publish Closed-Loop Growth (GA4 + GSC + n8n)"]
        GA["GA4 Weekly Metrics\n(Bounce Rate, Avg Time on Page)"]
        GSC["GSC Weekly Metrics\n(Impressions, Clicks, CTR, Position)"]
        N8N["n8n Monthly Orchestrator + LLM\n(Diagnose Performance & Suggest Edits)"]
        ALERT["Monthly Actionable Alert\n(Slack / Email / Refresh Trigger)"]
        PUB --> GA
        PUB --> GSC
        GA --> N8N
        GSC --> N8N
        N8N --> ALERT
        ALERT -. "Refresh Feedback Loop" .-> VS
    end
```

## AEO + SEO Blog Optimization Workflow

```mermaid
sequenceDiagram
    participant Semrush as SEMrush API
    participant LLMs as ChatGPT / Gemini / Claude / AI Overviews
    participant Research as Cited Page Analyzer
    participant Blog as AEO Blog Agent
    participant Site as Website / CMS
    participant Track as GA4 + GSC (Weekly)
    participant n8n as n8n + LLM (Monthly)

    Semrush->>LLMs: Send target SEO keywords & search intent
    LLMs->>Research: Return answers + cited source URLs
    Research->>Blog: Extract winning patterns (direct answers, stats, FAQ schema)
    Blog->>Site: Publish market-ready eBook, Case Study & AEO Blog
    Site->>Track: Collect weekly bounce rate, time on page, impressions, clicks
    Track->>n8n: Feed 30-day performance trends
    n8n-->>Site: Monthly message with prioritized page improvement actions
```

## Quick Start

### 1. Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
```

### 2. Run Full Content + AEO/SEO Waterfall (Offline Demo Mode)
```bash
python -m content_engine.cli run --topic "Automated Cloud Cost Optimization" --demo
```
Outputs generated in `./outputs/`:
- `01_ebook.md` (Market-ready eBook)
- `02_case_study.md` (Market-ready Case Study)
- `03_aeo_seo_blog.md` (AEO + SEO optimized Blog with Direct Answer block & JSON-LD FAQ schema)
- `aeo_research_brief.json` (SEMrush keywords + ChatGPT/Gemini/Claude citation analysis)
- `pipeline_manifest.json`

### 3. Run Monthly GA4 + GSC + n8n Performance Optimizer (Demo Mode)
```bash
python -m content_engine.cli optimize --url "https://yourdomain.com/blog/cloud-cost-optimization" --asset-type blog --demo
```
Exports `./outputs/monthly_optimization_report.json` ready to send via `n8n/monthly_ga4_gsc_optimizer.json`.

### 4. Import n8n Workflow
Import `n8n/monthly_ga4_gsc_optimizer.json` directly into your n8n instance and set `GA4_PROPERTY_ID`, `GSC_SITE_URL`, and your LLM/Slack credentials.
