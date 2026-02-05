from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
from dotenv import load_dotenv

from .graph import build_graph
from .state import GraphState

async def run_graph(args):
    state = GraphState(ticker=args.ticker, window_days=args.days, depth=args.depth, debug=args.debug)

    graph = build_graph()
    final_dict = await graph.ainvoke(state)

    # Convert dict back to GraphState
    final = GraphState(**final_dict)

    return final

def main():
    load_dotenv()

    p = argparse.ArgumentParser(description="Stock Research Sidekick (Alpha Vantage + Serper)")
    p.add_argument("--ticker", required=True, help="Ticker symbol, e.g. AAPL")
    p.add_argument("--days", type=int, default=30, choices=[7, 30, 90], help="Time window in days")
    p.add_argument("--depth", default="standard", choices=["quick", "standard", "deep"], help="Research depth")
    p.add_argument("--debug", action="store_true", help="Write debug artifacts to outputs/debug/")
    args = p.parse_args()

    final = asyncio.run(run_graph(args))

    out_dir = Path("./outputs")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{final.ticker}_{final.window_days}d.md"
    out_path.write_text(final.brief_md or "", encoding="utf-8")

    print(final.brief_md or "")
    print(f"\nSaved: {out_path}")

    if args.debug:
        dbg = out_dir / "debug"
        dbg.mkdir(parents=True, exist_ok=True)
        (dbg / f"{final.ticker}_{final.window_days}d_state.json").write_text(
            json.dumps(final.model_dump(), indent=2),
            encoding="utf-8",
        )
        print(f"Debug state saved: {dbg}")

if __name__ == "__main__":
    main()
