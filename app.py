"""
YouTube Giants — Streamlit Dashboard
Run: streamlit run app.py
"""
import json
import base64
import streamlit as st

# ── page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="YouTube Giants",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    with open("analysis_results.json", "r") as f:
        return json.load(f)

data = load_data()
ins  = data["insights"]
idp  = data["insights_deep"]
c    = data["charts"]

def chart_img(key):
    """Return an st.image-ready bytes object from a base64 PNG."""
    return base64.b64decode(c[key])

def show_chart(key, title, caption=""):
    if key in c:
        st.subheader(title)
        if caption:
            st.caption(caption)
        st.image(chart_img(key), use_container_width=True)
    else:
        st.warning(f"Chart '{key}' not available.")

# ── sidebar navigation ────────────────────────────────────────────────────────
st.sidebar.title("📊 YouTube Giants")
st.sidebar.caption("Top Channels · Data Analysis")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    [
        "Overview",
        "Key Insights",
        "Conclusion",
        "Charts — Subscribers",
        "Charts — Views",
        "Charts — Earnings",
        "Charts — Geography",
        "Charts — Growth",
        "Charts — Categories",
    ],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
**Student Details**

| | |
|---|---|
| Name | Sinchana Shetty |
| Roll | 26250200 |
| Branch | MCA |
| Year | 1st Year |
| College | St. Aloysius |
| Date | 19/12/2026 |
"""
)
st.sidebar.markdown(
    "**Data Source:** [Kaggle](https://www.kaggle.com/datasets/mashlyn/)"
)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
if page == "Overview":
    st.title("Global YouTube Top Channels")
    st.caption("What makes a channel huge? A data analysis of 873 channels.")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Channels Analysed", f"{data['clean_rows']:,}")
    col2.metric("Most Subscribed", ins["top_channel"], f"{ins['top_subs']}M subs")
    col3.metric("Top Country", ins["top_country"], f"{ins['top_country_cnt']} channels")
    col4.metric("Top Category", ins["top_category"])

    st.markdown("---")
    col5, col6 = st.columns(2)
    col5.metric("Avg Subscribers", f"{ins['avg_subs']}M", f"median {ins['median_subs']}M")
    col6.metric("Top Earner", ins["top_earner"], f"${ins['top_earn_val']}M/yr")

    st.markdown("---")
    st.subheader("Dataset at a glance")
    st.markdown(
        f"""
- **{data['clean_rows']:,} channels** across **{data['clean_cols']} features** after cleaning
- Channels from **{data['insights']['top_country']}** dominate ({ins['top_country_cnt']} channels, 35.9 %)
- Earliest channel in the dataset was founded in **{ins['oldest_year']}**
- The channel with the most uploads posted **{ins['most_uploads_val']:,} videos** ({ins['most_uploads_ch']})
- Estimated yearly earnings range from **$0 to $163M**
"""
    )

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: KEY INSIGHTS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Key Insights":
    st.title("💡 Key Insights")
    st.caption(
        "5 ranked findings — headline number · supporting chart · "
        "plain-English explanation · what the data shows vs. what we cannot conclude · statistical evidence."
    )

    RANK_COLORS = {1: "#f97316", 2: "#3b82d4", 3: "#7c5cd8", 4: "#22c55e", 5: "#06b6d4"}
    RANK_LABELS = {1: "★ Most Important", 2: "#2", 3: "#3", 4: "#4", 5: "#5"}
    CONF_LABELS = {1: "HIGH", 2: "HIGH", 3: "HIGH", 4: "HIGH", 5: "MODERATE"}

    for ikey in ["i1", "i2", "i3", "i4", "i5"]:
        d = idp[ikey]
        rank = d["rank"]
        rc   = RANK_COLORS[rank]

        with st.container(border=True):
            # ── header row ──
            badge_col, title_col = st.columns([1, 8])
            badge_col.markdown(
                f"<span style='background:{rc}22;color:{rc};border:1px solid {rc};"
                f"border-radius:4px;font-size:11px;font-weight:800;padding:3px 10px'>"
                f"{RANK_LABELS[rank]}</span>",
                unsafe_allow_html=True,
            )
            title_col.markdown(f"### {d['title']}")

            # ── big number + badges ──
            num_col, chart_col = st.columns([1, 3])
            with num_col:
                st.markdown(
                    f"<div style='font-size:48px;font-weight:900;color:{rc};line-height:1'>"
                    f"{d['number']}</div>"
                    f"<div style='font-size:11px;color:#888;margin-top:4px'>{d['number_label']}</div>",
                    unsafe_allow_html=True,
                )
                pv = d.get("p_val", None)
                if pv is not None:
                    p_str = "< 0.001" if pv < 0.001 else f"= {pv:.4f}"
                    p_color = "green" if pv < 0.05 else "orange"
                    st.markdown(f"**p {p_str}** · :{p_color}[●]")
                if d.get("n"):
                    st.caption(f"n = {d['n']:,}")
                st.caption(f"Confidence: **{CONF_LABELS[rank]}**")

            with chart_col:
                chart_key = d.get("chart_key")
                if chart_key and chart_key in c:
                    st.image(chart_img(chart_key), use_container_width=True)

            # ── so what ──
            st.markdown(
                f"<div style='background:#fffbeb;border-left:4px solid #f59e0b;"
                f"border-radius:4px;padding:10px 14px;margin:8px 0;font-size:13px'>"
                f"<strong>So what?</strong> {d['so_what']}</div>",
                unsafe_allow_html=True,
            )

            # ── shows vs cannot conclude ──
            show_col, guess_col = st.columns(2)
            show_col.success(f"**What the data shows:** {d['shows']}")
            guess_col.error(f"**Cannot conclude:** {d['guesses']}")

            # ── statistical evidence ──
            with st.expander("Statistical evidence"):
                st.code(d["confidence"], language=None)

    # limitations
    st.markdown("---")
    st.subheader("Known Limitations & Caveats")
    for lim in idp["limitations"]:
        parts = lim.split(":", 1)
        if len(parts) == 2:
            st.warning(f"**{parts[0]}:** {parts[1].strip()}")
        else:
            st.warning(lim)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Conclusion":
    st.title("📝 Conclusion")
    st.caption("Plain-English summary — written for a non-technical manager.")

    st.info(
        f"**Executive Summary:** We analysed {data['clean_rows']:,} of YouTube's most-subscribed channels "
        "and asked: what actually makes a channel huge? The short answer — **watch time beats follower count**, "
        "a few English-speaking countries dominate, Entertainment leads all categories, "
        "and the best time to start was 2014. Here is what the data shows, in plain English."
    )

    conclusions = [
        {
            "rank": "MOST IMPORTANT",
            "color": "orange",
            "title": "More views means more money — but more subscribers does not",
            "body": (
                "If you want to earn on YouTube, **views matter far more than subscribers**. "
                "YouTube pays channels per advertisement shown per view — not per follower. "
                "Our data shows that total video views predict a channel's earnings almost twice as "
                "reliably as subscriber count (r = 0.58 vs r = 0.44). "
                "Think of subscribers like a shop's loyalty-card holders — having many is nice, "
                "but money only comes in when they actually *walk through the door* (watch a video)."
            ),
            "action": (
                "A channel should focus on making videos people watch all the way through, "
                "not chasing subscriber milestones. Channels that upload very frequently can "
                "accumulate billions of total views even with modest subscriber numbers."
            ),
        },
        {
            "rank": "#2",
            "color": "blue",
            "title": "The United States dominates — but it is about language, not population",
            "body": (
                "**35.9 % of the world's top channels are from the United States**, "
                f"even though the US represents just 1 of 49 countries in the dataset. "
                "If channels were spread evenly, you'd expect roughly 2 % per country — "
                "the US has 18× that share. India is #2, but its channels average fewer subscribers than US ones."
            ),
            "action": (
                "English-language content can reach a global audience with no translation barrier. "
                "Non-English creators who break into the global top-1000 tend to operate in music or "
                "entertainment — genres that cross language lines more easily."
            ),
        },
        {
            "rank": "#3",
            "color": "violet",
            "title": "Entertainment owns the platform — but niche categories have less competition",
            "body": (
                "**1 in 4 top channels (24.4 %) is in Entertainment**; Music is second. "
                "Together they account for roughly 40 % of all top channels. "
                "The distribution is statistically very unequal — certain categories genuinely "
                "produce far more mega-channels than others."
            ),
            "action": (
                "Entertainment has the most channels but also the most competition. "
                "Smaller categories like Education, Science, and Gaming have fewer top-channel incumbents, "
                "meaning a creator with a focused audience may face a less crowded field."
            ),
        },
        {
            "rank": "#4",
            "color": "green",
            "title": "Even the #1 channel earns far less than the highest earner — subs ≠ income",
            "body": (
                "**T-Series** has the most subscribers (245M) but is not the top earner. "
                "The highest estimated yearly earnings reach **$163M/yr**, "
                "and that channel is not #1 by subscribers. "
                "The average top channel earns about $7.5M/yr; the median is $3M/yr — "
                "a small number of channels earn extraordinarily more than the rest."
            ),
            "action": (
                "Subscriber count is a poor proxy for a channel's commercial value. "
                "A brand looking for a sponsorship partner should look at total views, recent view velocity, "
                "and the content category's ad rate — not just follower count."
            ),
        },
        {
            "rank": "#5",
            "color": "blue",
            "title": "The golden era of launching a top channel was 2014 — the window is narrowing",
            "body": (
                "**94 of today's top channels launched in 2014** — more than any other single year. "
                "Since then, the number of new channels breaking into the top tier has fallen sharply "
                "(Spearman ρ = −1.0 post-2014). "
                "This does not mean new channels cannot succeed — it means the bar is higher, "
                "because early movers have years of watch history, algorithm trust, and audience loyalty."
            ),
            "action": (
                "New entrants need a stronger content differentiator than ever before. "
                "Trend-riding or generic content is unlikely to break through; "
                "a specific, underserved niche gives the best chance."
            ),
        },
    ]

    color_map = {
        "orange": "🟠", "blue": "🔵", "green": "🟢", "violet": "🟣"
    }

    for i, con in enumerate(conclusions, 1):
        with st.expander(f"{color_map.get(con['color'], '●')} {con['rank']} — {con['title']}", expanded=(i == 1)):
            st.markdown(con["body"])
            st.markdown(f"> **What this means in practice:** {con['action']}")

    st.markdown("---")
    st.error(
        "**Important caveats before acting on this:**\n\n"
        "- **Snapshot bias** — Rankings change daily; these numbers are point-in-time only.\n"
        "- **Earnings are estimates** — Real earnings include sponsorships and merchandise not in this dataset.\n"
        "- **Correlation ≠ causation** — Views correlating with earnings does not mean buying views increases revenue.\n"
        "- **Survivorship bias** — We only see the winners; failed channels are invisible in this data."
    )

elif page == "Charts \u2014 Subscribers":
    st.title("👥 Subscriber Analysis")
    show_chart("top10_subs", "Top 10 Channels by Subscribers",
               "Sorted by value · blue bar = #1 channel · grey = rest")
    show_chart("box_subs_category", "Subscribers by Category — Box Plot",
               "Ordered by median · blue box = highest-median category · orange line = median · values annotated")
    show_chart("scatter", "Subscribers vs Total Video Views (Scatter)")

elif page == "Charts — Views":
    st.title("▶️ Video Views Analysis")
    show_chart("top10_views", "Top 10 Channels by Total Video Views",
               "Sorted by value · purple bar = #1 channel")
    show_chart("scatter_uploads_views", "Uploads vs Total Video Views — Log–Log",
               "Both axes log-scale · colour = content category · shows whether more uploads = more views")

elif page == "Charts — Earnings":
    st.title("💰 Earnings Analysis")
    show_chart("earnings_cat", "Avg Highest Yearly Earnings by Category (Top 10)",
               "Sorted by value · orange bar = top earning category")

elif page == "Charts — Geography":
    st.title("🌍 Geographic Distribution")
    show_chart("world_map", "World Map — Channel Count per Country",
               "Bubble size = number of channels · blue = #1 country · top 5 labelled")
    show_chart("country_bar_full", "Top 20 Countries — Channel Count + Avg Subscribers",
               "Green bar = #1 country · labels show count · avg subscriber size per country")
    show_chart("country_bar", "Top 10 Countries (compact)")

elif page == "Charts — Growth":
    st.title("📈 Channel Growth Over Time")
    show_chart("created_year", "Channels Created Per Year",
               "Orange dot = peak year (2014, 94 channels) · sharp decline post-peak")

elif page == "Charts — Categories":
    st.title("🏷️ Categories & Channel Types")
    col1, col2 = st.columns(2)
    with col1:
        show_chart("category_pie", "Category Share (100% Stacked Bar)")
    with col2:
        show_chart("channel_type", "Channel Type Distribution")
