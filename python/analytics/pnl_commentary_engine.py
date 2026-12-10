"""Automated 5-Card P&L vs. Budget Variance Commentary Engine."""
from __future__ import annotations

from typing import Dict
import pandas as pd
from python.utils.db_connector import query_df


SECTIONS = [
    ("Net Sales", "Net Sales"),
    ("Food & Supply Costs (COGS)", "COGS"),
    ("Staff & Labour Costs", "Restaurant Labour"),
    ("Controllable Operating Costs", "Controllable OPEX"),
    ("Fixed & Non-Controllable Costs", "Non-Controllable OPEX"),
]


def generate_pnl_commentaries(
    fiscal_year: str = "FY2027",
    fiscal_period: str = "P10",
    casa_id: str | None = None,
) -> Dict[str, str]:
    """Produce 5 executive variance commentaries matching the Management P&L cards."""
    where_casa = "AND CasaID = ?" if casa_id else ""
    params = [fiscal_year, fiscal_period] + ([casa_id] if casa_id else [])

    df = query_df(
        f"""
        SELECT
            Level1Section,
            Level2Group,
            Level3LineItem,
            VarianceFavorableDirection,
            SUM(ActualRM) AS ActualRM,
            SUM(BudgetRM) AS BudgetRM,
            SUM(VarianceVsBudgetFavorableRM) AS FavVarRM
        FROM vw_pnl_full_waterfall
        WHERE FiscalYear = ? AND FiscalPeriod = ? {where_casa}
        GROUP BY 1, 2, 3, 4
        """,
        params,
    )
    if df.empty:
        return {k: "No P&L records available for selection." for k, _ in SECTIONS}

    commentaries: Dict[str, str] = {}
    for card_key, filter_name in SECTIONS:
        if filter_name in ("Controllable OPEX", "Non-Controllable OPEX"):
            sub = df[df["Level2Group"] == filter_name].copy()
        else:
            sub = df[df["Level1Section"] == filter_name].copy()

        if sub.empty:
            commentaries[card_key] = f"{card_key}: No budget or actual activity."
            continue

        tot_act = float(sub["ActualRM"].sum())
        tot_bud = float(sub["BudgetRM"].sum())
        tot_fav = float(sub["FavVarRM"].sum())
        pct = 100.0 * tot_fav / abs(tot_bud) if abs(tot_bud) > 1e-6 else 0.0
        status_word = "better than budget" if tot_fav >= 0 else ("worse than budget" if filter_name == "Net Sales" else "over budget")

        top_pos = sub.sort_values("FavVarRM", ascending=False).head(2)
        top_neg = sub.sort_values("FavVarRM", ascending=True).head(2)

        pos_str = "; ".join(
            f"{r['Level3LineItem']} (+RM {r['FavVarRM']:,.0f})"
            for _, r in top_pos.iterrows()
            if r["FavVarRM"] > 0
        ) or "None"
        neg_str = "; ".join(
            f"{r['Level3LineItem']} (-RM {abs(r['FavVarRM']):,.0f})"
            for _, r in top_neg.iterrows()
            if r["FavVarRM"] < 0
        ) or "None"

        commentaries[card_key] = (
            f"Actual RM {tot_act:,.0f} vs. Budget RM {tot_bud:,.0f} "
            f"({'+' if tot_fav >= 0 else '-'}RM {abs(tot_fav):,.0f}, {pct:+.1f}% {status_word}). "
            f"Biggest boost: {pos_str}. Main drag: {neg_str}."
        )
    return commentaries
