import urllib.parse
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

import data_pipeline as dp

st.set_page_config(
    page_title="NationNow — Live Global Intelligence",
    page_icon="🌐",
    layout="wide",
)

st.markdown(
    """
    <style>
    /* Deep Midnight Aurora + Global Coordinate Grid Background */
    .stApp {
        background-color: #070d1f;
        background-image:
            url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'%3E%3Cpath d='M 120 0 L 0 0 0 120' fill='none' stroke='rgba(56, 189, 248, 0.06)' stroke-width='1'/%3E%3Ccircle cx='60' cy='60' r='1.5' fill='rgba(56, 189, 248, 0.14)'/%3E%3C/svg%3E"),
            radial-gradient(circle at 15% 15%, rgba(14, 165, 233, 0.22) 0%, transparent 45%),
            radial-gradient(circle at 85% 25%, rgba(99, 102, 241, 0.20) 0%, transparent 45%),
            radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.12) 0%, transparent 50%),
            linear-gradient(135deg, #050914 0%, #0b152e 50%, #091d36 100%);
        background-attachment: fixed;
    }

    /* Transparent Frosted Header Bar */
    [data-testid="stHeader"] {
        background: rgba(5, 9, 20, 0.35);
        backdrop-filter: blur(8px);
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
    }

    /* Frosted Glass Cards for Leadership, Weather & News */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(15, 23, 42, 0.58) !important;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.20) !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
        transition: border-color 0.2s ease;
    }

    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(56, 189, 248, 0.45) !important;
    }

    /* Glass Pill Cards for GDP, PCI, HDI & Currency Metrics */
    [data-testid="stMetric"] {
        background: rgba(15, 23, 42, 0.52);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25);
    }

    /* Leader Portraits */
    img {
        border-radius: 14px;
        object-fit: cover;
        border: 1px solid rgba(255, 255, 255, 0.15);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌐 NationNow")
st.caption("Live Leadership, Economy, Stock Markets, Weather & Global Developments")

with st.spinner("Loading live global data..."):
    all_countries = dp.get_all_countries_data()
    fx_rates = dp.fetch_usd_exchange_rates()

sorted_countries = sorted(all_countries.values(), key=lambda x: x["name"])
name_to_iso = {f"{c['name']} ({c['iso3']})": c["iso3"] for c in sorted_countries}
options = list(name_to_iso.keys())
default_idx = options.index("India (IND)") if "India (IND)" in options else 0

top_col1, top_col2 = st.columns([4, 1])
with top_col1:
    selected_label = st.selectbox("Search or select a country", options, index=default_idx)
with top_col2:
    st.write("")
    st.write("")
    refresh = st.button("🔄 Refresh", use_container_width=True)

country = all_countries[name_to_iso[selected_label]]
if hasattr(dp, "fetch_country_governance"):
    country = {**country, **dp.fetch_country_governance(country["iso3"], force_refresh=refresh)}
gov_type = dp.get_government_type(country) if hasattr(dp, "get_government_type") else "Democracy"
badge_color = "green" if gov_type == "Democracy" else "red"

st.markdown(
    f"## {country['name']} ({country['iso3']})  \n"
    f"**Government:** :{badge_color}[**{gov_type}**] &nbsp;|&nbsp; **System:** {country.get('form_of_gov', 'Not listed')}"
)

st.divider()

# 1. Leadership Section with Photos
st.subheader("🏛️ Leadership")
hos_name = country.get("head_of_state") or "Not listed"
hog_name = country.get("head_of_gov") or "Not listed"
hos_img = country.get("head_of_state_img", "")
hog_img = country.get("head_of_gov_img", "")

if hog_name in ("Not listed", "N/A"):
    hog_name = f"{hos_name} (Executive)" if hos_name not in ("Not listed", "N/A") else "Not listed"
    hog_img = hos_img
elif not hog_img and hog_name == hos_name:
    hog_img = hos_img
lead1, lead2 = st.columns(2)
with lead1:
    with st.container(border=True):
        c_img, c_txt = st.columns([1, 2])
        with c_img:
            if hos_img:
                st.image(hos_img, width=130)
            else:
                st.markdown("### 👤")
        with c_txt:
            st.caption("HEAD OF THE STATE")
            st.markdown(f"### {hos_name}")

with lead2:
    with st.container(border=True):
        c_img, c_txt = st.columns([1, 2])
        with c_img:
            if hog_img:
                st.image(hog_img, width=130)
            else:
                st.markdown("### 👤")
        with c_txt:
            st.caption("HEAD OF THE GOVERNMENT")
            st.markdown(f"### {hog_name}")

# 2. Economy, Currency & HDI Cards
st.subheader("📊 Economy, Currency & Development")
m1, m2, m3, m4 = st.columns(4)

gdp_rank = f"Rank #{country['gdp_rank']}" if country.get("gdp_rank") else "Unranked"
pci_val = country.get("pci")
pci_str = f"${pci_val:,.0f}" if pci_val is not None else "N/A"
pci_rank = f"Rank #{country['pci_rank']}" if country.get("pci_rank") else "Unranked"
hdi_val = f"{country['hdi']:.3f}" if country.get("hdi") is not None else "N/A"
hdi_rank = f"Rank #{country['hdi_rank']}" if country.get("hdi_rank") else "Unranked"

m1.metric("GDP", dp.format_gdp(country.get("gdp")), gdp_rank, delta_color="off")
m2.metric("Per Capita Income", pci_str, pci_rank, delta_color="off")
m3.metric("HDI Ranking", hdi_rank, f"Score: {hdi_val}", delta_color="off")
m4.metric("Currency vs USD", dp.format_currency_vs_usd(country, fx_rates).split("(")[0].strip())


def _get_stock_chart(iso3: str, force_refresh: bool):
    if hasattr(dp, "fetch_stock_chart_data"):
        return dp.fetch_stock_chart_data(iso3, force_refresh=force_refresh)
    indices = getattr(dp, "COUNTRY_INDICES", {})
    if iso3 not in indices:
        return None
    symbol, index_name = indices[iso3]
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}"
    try:
        resp = requests.get(
            url,
            params={"interval": "1d", "range": "1mo"},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10,
        )
        resp.raise_for_status()
        result = resp.json()["chart"]["result"][0]
        meta = result["meta"]
        timestamps = result.get("timestamp", [])
        closes_raw = result.get("indicators", {}).get("quote", [{}])[0].get("close", [])
        dates, closes = [], []
        for ts, val in zip(timestamps, closes_raw):
            if val is not None:
                dates.append(datetime.fromtimestamp(ts).strftime("%d %b"))
                closes.append(round(float(val), 2))
        price = float(meta.get("regularMarketPrice") or (closes[-1] if closes else 0))
        prev_close = float(
            meta.get("chartPreviousClose")
            or meta.get("previousClose")
            or (closes[-2] if len(closes) > 1 else price)
        )
        diff = price - prev_close
        pct = (diff / prev_close * 100) if prev_close else 0.0
        return {
            "index_name": index_name,
            "price": price,
            "diff": diff,
            "pct": pct,
            "dates": dates,
            "closes": closes,
        }
    except Exception:
        return None


# 3. Stock Market Graph & Live Weather
st.divider()
col_stock, col_weather = st.columns([2, 1])

with col_stock:
    st.subheader("📈 Stock Market Performance (30 Days)")
    stock_data = _get_stock_chart(country["iso3"], force_refresh=refresh)
    if stock_data and stock_data["closes"]:
        is_up = stock_data["diff"] >= 0
        line_color = "#16a34a" if is_up else "#dc2626"
        arrow = "UP ▲" if is_up else "DOWN ▼"
        sign = "+" if is_up else ""

        st.metric(
            label=stock_data["index_name"],
            value=f"{stock_data['price']:,.2f}",
            delta=f"{arrow} {sign}{stock_data['diff']:,.2f} ({sign}{stock_data['pct']:.2f}%)",
            delta_color="normal",
        )
        chart_df = pd.DataFrame(
            {"Date": stock_data["dates"], "Close": stock_data["closes"]}
        ).set_index("Date")
        st.area_chart(chart_df, color=line_color, height=220)
    else:
        st.info("No major benchmark stock index tracked for this country.")

with col_weather:
    st.subheader("🌤️ Current Weather")
    weather_text = dp.fetch_country_weather(country, force_refresh=refresh)
    with st.container(border=True):
        st.markdown(f"**{weather_text}**")
        st.caption(f"Capital: {country.get('capital') or country['name']}")

# 4. Top 3 Categorized Latest Developments with Direct Links
st.divider()
st.subheader(f"📰 Top 3 Latest Developments in {country['name']}")

news_map = dp.fetch_categorized_news(country["name"], country["iso3"], force_refresh=refresh)
news_cols = st.columns(3)

for idx, category in enumerate(("SOCIAL", "POLITICAL", "ECONOMIC")):
    item = news_map.get(category)
    with news_cols[idx]:
        with st.container(border=True):
            st.caption(f"**{category}**")
            if item:
                st.markdown(f"**{item['title']}**")
                st.caption(f"{item['source']} · {item['date']}")
                st.link_button("Read Full Article ↗", item["url"], use_container_width=True)
            else:
                st.write("No recent development found.")