# ═══════════════════════════════════════════════════════════════════════════════
#                    SCAM HONEYPOT API - INDIA AI BUILDATHON 2025
#                         Enterprise Edition v2.0
# ═══════════════════════════════════════════════════════════════════════════════

"""
🍯 Scam Honeypot API - Main FastAPI Application

An Agentic AI Honeypot that:
- Traps scammers using believable personas
- Extracts actionable intelligence (UPI, phones, accounts)
- Clusters fraud campaigns for threat intelligence
- Simulates law enforcement reporting

Built for India AI Impact Buildathon 2025
"""

from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time

from app.config import settings
from app.agents.orchestrator import orchestrator
from app.api.routes import api_router, enforcement_router
from app.utils.logger import setup_logging


# Setup logging
setup_logging()


# ─────────────────────────────────────────────────────────────────────────────
# LIFESPAN CONTEXT MANAGER
# ─────────────────────────────────────────────────────────────────────────────

BANNER = """
    ██╗  ██╗ ██████╗ ███╗   ██╗███████╗██╗   ██╗██████╗  ██████╗ ████████╗
    ██║  ██║██╔═══██╗████╗  ██║██╔════╝╚██╗ ██╔╝██╔══██╗██╔═══██╗╚══██╔══╝
    ███████║██║   ██║██╔██╗ ██║█████╗   ╚████╔╝ ██████╔╝██║   ██║   ██║   
    ██╔══██║██║   ██║██║╚██╗██║██╔══╝    ╚██╔╝  ██╔═══╝ ██║   ██║   ██║   
    ██║  ██║╚██████╔╝██║ ╚████║███████╗   ██║   ██║     ╚██████╔╝   ██║   
    ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚═╝      ╚═════╝    ╚═╝   

                    🍯 Agentic AI Scam Honeypot System
                    
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║   🎯 MISSION: Turn the tables on scammers using AI               ║
    ║                                                                   ║
    ║   ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ║
    ║   │  🎭 PERSONAS    │  │  🔍 DETECTION   │  │  🧠 INTEL       │  ║
    ║   │  10 Realistic   │  │  10 Scam Types  │  │  UPI/Phone/Bank │  ║
    ║   │  Indian Victims │  │  Hybrid AI+ML   │  │  Extraction     │  ║
    ║   └─────────────────┘  └─────────────────┘  └─────────────────┘  ║
    ║                                                                   ║
    ║   ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ║
    ║   │  📊 RISK        │  │  🔗 CAMPAIGNS   │  │  🚔 REPORTING   │  ║
    ║   │  Scoring with   │  │  Threat Intel   │  │  Law Enforce    │  ║
    ║   │  Explainability │  │  Clustering     │  │  Integration    │  ║
    ║   └─────────────────┘  └─────────────────┘  └─────────────────┘  ║
    ║                                                                   ║
    ╠═══════════════════════════════════════════════════════════════════╣
    ║         🏆 INDIA AI IMPACT BUILDATHON 2026                ║
    ╚═══════════════════════════════════════════════════════════════════╝
    
    Author  : AVINASH RAI
    GITHUB  : https://github.com/AvinashAnalytics/
    License : MIT
    Python  : 3.10+
"""

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    print(BANNER)
    print("🍯 Starting Scam Honeypot API...")
    await orchestrator.initialize()
    print("✅ Honeypot system initialized")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down Scam Honeypot API...")
    await orchestrator.shutdown()
    print("✅ Shutdown complete")


# ─────────────────────────────────────────────────────────────────────────────
# FASTAPI APPLICATION
# ─────────────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="🍯 Scam Honeypot API",
    description="""
## Agentic AI Honeypot for Scam Detection & Intelligence Extraction

### 🎯 India AI Impact Buildathon 2025

An enterprise-grade system that:
- **Traps scammers** using 10 realistic personas
- **Detects 10 scam types** with hybrid LLM + keyword detection
- **Extracts intelligence** (UPI, phones, bank accounts, URLs)
- **Generates threat intelligence** (campaigns, IOCs, TTPs)
- **Computes risk scores** with explainability
- **Simulates law enforcement** reporting (Cyber Police, UPI freeze)

### 🏆 Winning Features
- Adaptive Strategy Agent (True AI behavior)
- Campaign Clustering (Enterprise security)
- Risk Scoring Model (Research-backed)
- Law Enforcement Integration (Real-world ready)
    """,
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)


# ─────────────────────────────────────────────────────────────────────────────
# MIDDLEWARE
# ─────────────────────────────────────────────────────────────────────────────

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time * 1000, 2))
    return response


# ─────────────────────────────────────────────────────────────────────────────
# CORE ENDPOINTS
# ─────────────────────────────────────────────────────────────────────────────

from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse, tags=["Info"])
async def root():
    """Hacker-themed landing page with ASCII banner."""
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Sentinel Scam Honeypot</title>
        <style>
            body {{
                background-color: #0c0c0c;
                color: #00ff41;
                font-family: 'Courier New', Courier, monospace;
                padding: 40px;
                line-height: 1.5;
            }}
            pre {{
                font-size: 14px;
                color: #ff4b4b;
                text-shadow: 0 0 5px #ff4b4b;
            }}
            .container {{
                max-width: 900px;
                margin: auto;
            }}
            .metadata {{
                background: #1a1a1a;
                padding: 20px;
                border-radius: 8px;
                border: 1px solid #333;
                color: #fff;
            }}
            .key {{ color: #00ff41; font-weight: bold; }}
            .value {{ color: #00d2ff; }}
            h2 {{ border-bottom: 2px solid #00ff41; padding-bottom: 5px; }}
            a {{ color: #ffeb3b; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
        <div class="container">
            <pre>{BANNER}</pre>
            <div class="metadata">
                <h2>🚀 MISSION STATUS: OPERATIONAL</h2>
                <p><span class="key">Description:</span> <span class="value">Agentic AI Honeypot for Scam Detection & Intelligence Extraction</span></p>
                <p><span class="key">Version:</span> <span class="value">{settings.VERSION}</span></p>
                <p><span class="key">System Architecture:</span> <span class="value">Multi-Agent Orchestrator</span></p>
                <p><span class="key">Compliance:</span> <span class="value">DPDP Act 2023 (Sandbox Mode Active)</span></p>
                
                <h3>📍 EXPLORE ENDPOINTS</h3>
                <ul>
                    <li><a href="/docs">Swagger Documentation (/docs)</a></li>
                    <li><a href="/api/v1/stats">System Statistics (/stats)</a></li>
                    <li><a href="/api/v1/campaigns">Threat Intelligence Feed (/campaigns)</a></li>
                </ul>
                <p style="text-align: center; color: #888; font-size: 12px; margin-top: 20px;">
                    Built for India AI Impact Buildathon 2025
                </p>
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/api/v1/info", tags=["Info"])
async def api_info():
    """Root endpoint with API information in JSON format."""
    return {
        "banner": BANNER,
        "message": "🍯 Scam Honeypot API",
        "description": "Agentic AI Honeypot for Scam Detection & Intelligence Extraction",
        "version": settings.VERSION,
        "buildathon": "India AI Impact Buildathon 2025",
        "ai_engine": {
            "architecture": "Multi-Agent Orchestrator",
            "agents": ["ScamDetector", "PersonaEngine", "IntelExtractor", "AdaptiveStrategy", "ThreatEngine", "RiskScorer"],
            "detection_methods": ["keyword_matching", "heuristic_scoring", "llm_classification"],
            "risk_model": "ensemble_weighted_scoring_v1"
        },
        "explainability": {
            "method": "Keyword density + risk heuristics + threat intelligence",
            "transparency": True,
            "output_format": "Human-readable risk explanations in JSON"
        },
        "national_use_case": [
            "Cyber Crime Cell Intelligence Feed",
            "UPI Fraud Prevention via NPCI Integration",
            "TRAI Scam Call Monitoring",
            "RBI Fraud Pipeline Integration"
        ],
        "features": [
            "10 scam types detection",
            "10 believable personas",
            "Threat intelligence clustering",
            "Risk scoring with explainability",
            "Autonomous Multi-Agent Simulation",
            "DPDP Act 2023 Compliance (Sandbox Mode)",
            "Victim Protection & Public Awareness Bot",
            "SOC SIEM Integration (JSONL Export)"
        ],
        "endpoints": {
            "analyze": "/api/v1/analyze (POST)",
            "scam_types": "/api/v1/scam-types (GET)",
            "personas": "/api/v1/personas (GET)",
            "stats": "/api/v1/stats (GET)",
            "campaigns": "/api/v1/campaigns (GET)",
            "recommend_upi_action": "/api/v1/enforcement/recommend-upi-action (POST)",
            "protection_advice": "/api/v1/enforcement/protection-advice (GET)",
            "awareness_message": "/api/v1/enforcement/awareness-message (GET)",
            "siem_export": "/api/v1/intelligence/siem-export (GET)",
            "docs": "/docs"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.VERSION,
        "llm_available": orchestrator.llm_client.is_available if orchestrator.llm_client else False,
        "features": {
            "threat_intelligence": settings.ENABLE_THREAT_INTELLIGENCE,
            "law_enforcement": settings.ENABLE_LAW_ENFORCEMENT_API,
            "llm_detection": settings.ENABLE_LLM_DETECTION
        }
    }


# ─────────────────────────────────────────────────────────────────────────────
# INCLUDE ROUTERS
# ─────────────────────────────────────────────────────────────────────────────

app.include_router(api_router)
app.include_router(enforcement_router)

# 🔥 DECOY SYSTEM (REAL HONEYPOT ASSETS)
from app.decoys.fake_endpoints import router as decoy_router
app.include_router(decoy_router)


# ─────────────────────────────────────────────────────────────────────────────
# ERROR HANDLERS
# ─────────────────────────────────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": str(exc),
            "path": str(request.url)
        }
    )


# ─────────────────────────────────────────────────────────────────────────────
# RUN APPLICATION
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
