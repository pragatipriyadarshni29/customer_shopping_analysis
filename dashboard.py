import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Shopping Behavior Dashboard", layout="wide", page_icon="🛍️")

st.markdown("""
    <style>
    body { background-color: #0f1117; }
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #252a3a);
        border-radius: 12px;
        padding: 20px 24px;
        border-left: 4px solid #7c6af7;
        margin-bottom: 8px;
    }
    .metric-label { color: #8b92a5; font-size: 13px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; }
    .metric-value { color: #f0f2f6; font-size: 28px; font-weight: 700; margin-top: 4px; }
    .metric-delta { color: #6fcf97; font-size: 13px; margin-top: 2px; }
    .section-title {
        color: #c5c9d6;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        margin: 32px 0 12px 0;
        padding-bottom: 6px;
        border-bottom: 1px solid #2a2f42;
    }
    .stSelectbox label, .stMultiSelect label { color: #8b92a5 !important; font-size: 12px !important; }
    div[data-testid="stSidebar"] { background-color: #151823; }
    </style>
""", unsafe_allow_html=True)

COLORS = ["#7c6af7", "#f7886a", "#6fcf97", "#f2c94c", "#56ccf2", "#eb5757", "#bb87fc", "#43b89c"]

@st.cache_data
def load_data():
    df = pd.read_csv("customer.csv")
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    df["segment"] = df["previous_purchases"].apply(
        lambda x: "New" if x == 1 else ("Returning" if x <= 10 else "Loyal")
    )
    return df

df = load_data()

# ── Sidebar filters ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛍️ Filters")
    st.markdown("---")

    seasons = st.multiselect("Season", sorted(df["season"].unique()), default=sorted(df["season"].unique()))
    categories = st.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
    genders = st.multiselect("Gender", sorted(df["gender"].unique()), default=sorted(df["gender"].unique()))
    subscription = st.multiselect("Subscription", sorted(df["subscription_status"].unique()), default=sorted(df["subscription_status"].unique()))
    age_groups = st.multiselect("Age Group", sorted(df["age_group"].unique()), default=sorted(df["age_group"].unique()))

    st.markdown("---")
    spend_min, spend_max = int(df["purchase_amount"].min()), int(df["purchase_amount"].max())
    spend_range = st.slider("Purchase Amount ($)", spend_min, spend_max, (spend_min, spend_max))

fdf = df[
    df["season"].isin(seasons) &
    df["category"].isin(categories) &
    df["gender"].isin(genders) &
    df["subscription_status"].isin(subscription) &
    df["age_group"].isin(age_groups) &
    df["purchase_amount"].between(*spend_range)
]

# ── Header ───────────────────────────────────────────────────────────
st.markdown("# 🛍️ Customer Shopping Behavior")
st.markdown(f"<span style='color:#8b92a5;font-size:14px'>Showing **{len(fdf):,}** of **{len(df):,}** customers based on active filters</span>", unsafe_allow_html=True)
st.markdown("")

# ── KPI Cards ────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>Total Revenue</div>
    <div class='metric-value'>${fdf['purchase_amount'].sum():,.0f}</div></div>""", unsafe_allow_html=True)
with k2:
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>Avg Spend</div>
    <div class='metric-value'>${fdf['purchase_amount'].mean():.1f}</div></div>""", unsafe_allow_html=True)
with k3:
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>Avg Rating</div>
    <div class='metric-value'>{fdf['review_rating'].mean():.2f} ⭐</div></div>""", unsafe_allow_html=True)
with k4:
    sub_pct = (fdf["subscription_status"] == "Yes").mean() * 100
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>Subscribed</div>
    <div class='metric-value'>{sub_pct:.1f}%</div></div>""", unsafe_allow_html=True)
with k5:
    disc_pct = (fdf["discount_applied"] == "Yes").mean() * 100
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>Discount Rate</div>
    <div class='metric-value'>{disc_pct:.1f}%</div></div>""", unsafe_allow_html=True)

plot_cfg = dict(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=30, b=10, l=10, r=10))

# ── Row 1 ─────────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Revenue & Spending</div>", unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("**Revenue by Gender**")
    d = fdf.groupby("gender")["purchase_amount"].sum().reset_index()
    fig = px.bar(d, x="gender", y="purchase_amount", color="gender", color_discrete_sequence=COLORS)
    fig.update_layout(**plot_cfg, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.markdown("**Revenue by Age Group**")
    d = fdf.groupby("age_group")["purchase_amount"].sum().reset_index().sort_values("purchase_amount", ascending=False)
    fig = px.bar(d, x="age_group", y="purchase_amount", color="age_group", color_discrete_sequence=COLORS)
    fig.update_layout(**plot_cfg, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with c3:
    st.markdown("**Revenue by Category**")
    d = fdf.groupby("category")["purchase_amount"].sum().reset_index()
    fig = px.pie(d, names="category", values="purchase_amount", hole=0.45, color_discrete_sequence=COLORS)
    fig.update_layout(**plot_cfg)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 2 ─────────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Products & Ratings</div>", unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    st.markdown("**Top 10 Products by Average Rating**")
    d = fdf.groupby("item_purchased")["review_rating"].mean().nlargest(10).reset_index()
    fig = px.bar(d, x="review_rating", y="item_purchased", orientation="h", color="review_rating",
                 color_continuous_scale=["#7c6af7", "#f7886a"])
    fig.update_layout(**plot_cfg, showlegend=False, coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.markdown("**Top 5 Products with Highest Discount Rate**")
    d = fdf.groupby("item_purchased").apply(
        lambda x: (x["discount_applied"] == "Yes").mean() * 100
    ).nlargest(5).reset_index()
    d.columns = ["item_purchased", "discount_rate"]
    fig = px.bar(d, x="item_purchased", y="discount_rate", color="item_purchased", color_discrete_sequence=COLORS)
    fig.update_layout(**plot_cfg, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 3 ─────────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Customers & Loyalty</div>", unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("**Customer Segments**")
    d = fdf["segment"].value_counts().reset_index()
    fig = px.pie(d, names="segment", values="count", hole=0.45, color_discrete_sequence=COLORS)
    fig.update_layout(**plot_cfg)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.markdown("**Subscribers vs Non-Subscribers**")
    d = fdf.groupby("subscription_status").agg(
        avg_spend=("purchase_amount", "mean"),
        total_revenue=("purchase_amount", "sum"),
        customers=("customer_id", "count")
    ).reset_index()
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Avg Spend", x=d["subscription_status"], y=d["avg_spend"], marker_color=COLORS[0]))
    fig.add_trace(go.Bar(name="Customers", x=d["subscription_status"], y=d["customers"], marker_color=COLORS[1]))
    fig.update_layout(**plot_cfg, barmode="group")
    st.plotly_chart(fig, use_container_width=True)

with c3:
    st.markdown("**Repeat Buyers: Subscription Split**")
    d = fdf[fdf["previous_purchases"] > 5]["subscription_status"].value_counts().reset_index()
    fig = px.pie(d, names="subscription_status", values="count", hole=0.45, color_discrete_sequence=COLORS)
    fig.update_layout(**plot_cfg)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 4 ─────────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Shipping & Discounts</div>", unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    st.markdown("**Avg Purchase Amount by Shipping Type**")
    d = fdf.groupby("shipping_type")["purchase_amount"].mean().reset_index().sort_values("purchase_amount", ascending=False)
    fig = px.bar(d, x="shipping_type", y="purchase_amount", color="shipping_type", color_discrete_sequence=COLORS)
    fig.update_layout(**plot_cfg, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.markdown("**Discount Users Who Spent Above Average**")
    avg = fdf["purchase_amount"].mean()
    d = fdf[fdf["discount_applied"] == "Yes"].copy()
    d["above_avg"] = d["purchase_amount"] >= avg
    summary = d["above_avg"].value_counts().rename({True: "Above Average", False: "Below Average"}).reset_index()
    summary.columns = ["group", "count"]
    fig = px.pie(summary, names="group", values="count", hole=0.45, color_discrete_sequence=COLORS)
    fig.update_layout(**plot_cfg)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 5: Top 3 products per category ────────────────────────────────
st.markdown("<div class='section-title'>Top Products per Category</div>", unsafe_allow_html=True)
top3 = (
    fdf.groupby(["category", "item_purchased"])["customer_id"]
    .count().reset_index()
    .rename(columns={"customer_id": "orders"})
    .sort_values(["category", "orders"], ascending=[True, False])
)
top3 = top3.groupby("category").head(3).reset_index(drop=True)
fig = px.bar(top3, x="item_purchased", y="orders", color="category",
             facet_col="category", facet_col_wrap=4, color_discrete_sequence=COLORS)
fig.update_layout(**plot_cfg, showlegend=False)
fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.markdown("<center style='color:#8b92a5;font-size:12px'>Customer Shopping Behavior Analysis · Built with Streamlit & PostgreSQL</center>", unsafe_allow_html=True)
