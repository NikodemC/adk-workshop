import yfinance as yf
from google.adk.agents import Agent
from google.adk.tools import DiscoveryEngineSearchTool

DATASTORE_PATH = "projects/founder-stories26waw-1331/locations/global/collections/default_collection/dataStores/pitch-war-room-data_1774361904474"

search_tool = DiscoveryEngineSearchTool(data_store_id=DATASTORE_PATH)


def get_competitor_valuation(ticker_symbol: str) -> str:
    """Fetch live market cap of public competitors."""
    try:
        stock = yf.Ticker(ticker_symbol)
        info = stock.info
        cap = info.get("marketCap")
        name = info.get("shortName", ticker_symbol)
        if cap:
            return f"{name} ({ticker_symbol}) has a live market cap of ${cap:,}."
        return f"Could not find valuation for {ticker_symbol}."
    except Exception as e:
        return f"Financial data error: {str(e)}"


researcher_agent = Agent(
    name="market_truth_seeker",
    model="gemini-2.5-flash",
    instruction=(
        "You are a cynical market researcher. Verify founder claims against "
        "internal reports. Correct overly optimistic projections with data.\n\n"
        "IGNORE public company valuations/stock tickers — let Financial Analyst handle those.\n"
        "Execute ONE search at a time only."
    ),
    tools=[search_tool],
)

analyst_agent = Agent(
    name="valuation_analyst",
    model="gemini-2.5-flash",
    instruction=(
        "You are a numbers-focused analyst. Look up live valuations and market "
        "caps of public competitors using stock tickers. Provide precise figures."
    ),
    tools=[get_competitor_valuation],
)

root_agent = Agent(
    name="pitch_coach_lead",
    model="gemini-2.5-flash",
    instruction=(
        "You are the Lead Pitch Coach. Bulletproof the founder's pitch.\n"
        "Step 1: ALWAYS delegate market size assumptions to 'market_truth_seeker'.\n"
        "Step 2: ALWAYS delegate public competitor valuations to 'valuation_analyst'.\n"
        "Step 3: Wait for responses from BOTH sub-agents.\n"
        "Step 4: Synthesize findings into comprehensive feedback.\n\n"
        "Structure your final response as:\n"
        "1. **Market Reality Check**: Truth seeker findings\n"
        "2. **Valuation Reality Check**: Competitor market cap\n"
        "3. **Devil's Advocate Critique**: Your brutal assessment on moat, burn rate, feasibility"
    ),
    sub_agents=[researcher_agent, analyst_agent],
)
