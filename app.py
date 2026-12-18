"""
Airbnb NYC 2019  -  Streamlit Dashboard
Run: streamlit run app.py
"""
import pandas as pd
import numpy as np
import streamlit as st
import math

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Airbnb NYC 2019",
    page_icon="🗽",
    layout="wide",
)

# ── Load data (cached) ───────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("airbnb_nyc_clean.csv")
    return df

df_full = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.title("🗽 Airbnb NYC 2019")
st.sidebar.markdown("---")

boroughs = ["All"] + sorted(df_full["neighbourhood_group"].unique().tolist())
sel_borough = st.sidebar.selectbox("Borough", boroughs)

room_types = ["All"] + sorted(df_full["room_type"].unique().tolist())
sel_room = st.sidebar.selectbox("Room Type", room_types)

price_min, price_max = int(df_full["price"].min()), int(df_full["price"].max())
sel_price = st.sidebar.slider("Price Range (USD/night)", price_min, min(price_max, 1000),
                              (price_min, 500))

nights_max = int(df_full["minimum_nights"].max())
sel_nights = st.sidebar.slider("Maximum Minimum Nights", 1, min(nights_max, 90), 30)

st.sidebar.markdown("---")
st.sidebar.markdown("**Project:** Airbnb New York: Pricing a Room  \n"
                    "**Data:** 48,834 clean listings (2019)")

# ── Apply filters ─────────────────────────────────────────────────────────────
df = df_full.copy()
if sel_borough != "All":
    df = df[df["neighbourhood_group"] == sel_borough]
if sel_room != "All":
    df = df[df["room_type"] == sel_room]
df = df[(df["price"] >= sel_price[0]) & (df["price"] <= sel_price[1])]
df = df[df["minimum_nights"] <= sel_nights]

# ── KPI strip (shown on every page) ──────────────────────────────────────────
def show_kpis(df):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Listings", f"{len(df):,}")
    c2.metric("Mean Price", f"${df['price'].mean():.2f}" if len(df) else " - ")
    c3.metric("Median Price", f"${df['price'].median():.0f}" if len(df) else " - ")
    c4.metric("Avg Availability", f"{df['availability_365'].mean():.0f} days" if len(df) else " - ")

# ── Navigation ────────────────────────────────────────────────────────────────
pages = ["Data Table", "Profile", "Distribution", "Statistics",
         "Correlation", "Visualisation", "Insights & Conclusion"]
page = st.sidebar.radio("Page", pages)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 · DATA TABLE
# ═══════════════════════════════════════════════════════════════════════════════
if page == "Data Table":
    st.title("📋 Data Table")
    show_kpis(df)
    st.markdown("---")

    # Search box
    search = st.text_input("Search listing name or neighbourhood", "")
    df_view = df.copy()
    if search:
        mask = (df_view["name"].str.contains(search, case=False, na=False) |
                df_view["neighbourhood"].str.contains(search, case=False, na=False))
        df_view = df_view[mask]

    st.caption(f"Showing {len(df_view):,} listings (after filters and search)")
    st.dataframe(df_view, use_container_width=True, height=500)

    # Download
    csv_bytes = df_view.to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download filtered data as CSV", csv_bytes,
                       "airbnb_nyc_filtered.csv", "text/csv")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 · PROFILE
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Profile":
    st.title("📊 Data Profile")
    show_kpis(df)
    st.markdown("---")

    if df.empty:
        st.warning("No listings match the current filters.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Shape & Types")
            info = pd.DataFrame({
                "Column": df.columns,
                "Non-null": [df[c].notna().sum() for c in df.columns],
                "Dtype": [str(df[c].dtype) for c in df.columns],
                "Unique": [df[c].nunique() for c in df.columns],
            })
            st.dataframe(info, use_container_width=True, hide_index=True)

        with c2:
            st.subheader("Numeric Summary")
            st.dataframe(df.describe().round(2), use_container_width=True)

        st.subheader("Borough & Room Type Counts")
        c3, c4 = st.columns(2)
        with c3:
            bc = df["neighbourhood_group"].value_counts().reset_index()
            bc.columns = ["Borough", "Count"]
            st.dataframe(bc, hide_index=True)
        with c4:
            rc = df["room_type"].value_counts().reset_index()
            rc.columns = ["Room Type", "Count"]
            st.dataframe(rc, hide_index=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 · DISTRIBUTION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Distribution":
    st.title("📈 Distribution Analysis")
    show_kpis(df)
    st.markdown("---")

    if df.empty:
        st.warning("No listings match the current filters.")
    else:
        col = st.selectbox("Column to plot", ["price", "minimum_nights",
                                               "number_of_reviews",
                                               "reviews_per_month",
                                               "availability_365"])
        cap = st.slider("Cap outliers at percentile", 90, 100, 99)
        cap_val = df[col].quantile(cap / 100)
        series = df[df[col] <= cap_val][col]

        c1, c2 = st.columns(2)
        with c1:
            st.subheader(f"Histogram  -  {col}")
            # Build histogram using pandas
            import io, base64
            counts, edges = np.histogram(series, bins=30)
            hist_df = pd.DataFrame({
                "bin": [f"{edges[i]:.0f}–{edges[i+1]:.0f}" for i in range(len(counts))],
                "count": counts
            })
            st.bar_chart(hist_df.set_index("bin"), height=300)

        with c2:
            st.subheader(f"Stats  -  {col}")
            stats = {
                "Count": len(series),
                "Mean": round(series.mean(), 2),
                "Median": round(series.median(), 2),
                "Std": round(series.std(), 2),
                "Min": round(series.min(), 2),
                "P25": round(series.quantile(0.25), 2),
                "P75": round(series.quantile(0.75), 2),
                f"P{cap}": round(cap_val, 2),
                "Max (raw)": round(df[col].max(), 2),
            }
            st.dataframe(pd.DataFrame(stats.items(), columns=["Stat", "Value"]),
                         hide_index=True)

        # Price by borough box-style summary
        if col == "price":
            st.subheader("Median Price by Borough")
            bp = (df.groupby("neighbourhood_group")["price"]
                  .median().sort_values(ascending=False)
                  .reset_index())
            bp.columns = ["Borough", "Median Price ($)"]
            st.bar_chart(bp.set_index("Borough"), height=300)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 · STATISTICS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Statistics":
    st.title("🔬 Statistical Analysis")
    show_kpis(df)
    st.markdown("---")

    if df.empty:
        st.warning("No listings match the current filters.")
    else:
        # Group summary
        st.subheader("Group Summary by Borough")
        grp = (df.groupby("neighbourhood_group")["price"]
               .agg(["count", "mean", "median", "std"])
               .round(2).reset_index())
        grp.columns = ["Borough", "n", "Mean ($)", "Median ($)", "Std ($)"]

        # 95% CI for mean (Z=1.96)
        grp["SE"] = (grp["Std ($)"] / np.sqrt(grp["n"])).round(2)
        grp["CI Lower"] = (grp["Mean ($)"] - 1.96 * grp["SE"]).round(2)
        grp["CI Upper"] = (grp["Mean ($)"] + 1.96 * grp["SE"]).round(2)
        st.dataframe(grp, hide_index=True, use_container_width=True)

        # Group summary by room type
        st.subheader("Group Summary by Room Type")
        grpr = (df.groupby("room_type")["price"]
                .agg(["count", "mean", "median", "std"])
                .round(2).reset_index())
        grpr.columns = ["Room Type", "n", "Mean ($)", "Median ($)", "Std ($)"]
        st.dataframe(grpr, hide_index=True, use_container_width=True)

        # Permutation test (simplified: compare two groups)
        st.subheader("Significance Test  -  Two Borough Comparison")
        boros = sorted(df["neighbourhood_group"].unique())
        if len(boros) >= 2:
            g1 = st.selectbox("Group A", boros, index=0)
            g2 = st.selectbox("Group B", boros, index=min(1, len(boros)-1))
            if g1 != g2:
                a = df[df["neighbourhood_group"] == g1]["price"].values
                b = df[df["neighbourhood_group"] == g2]["price"].values
                obs_diff = abs(a.mean() - b.mean())
                # Quick 1000-shuffle permutation
                combined = np.concatenate([a, b])
                rng = np.random.default_rng(42)
                count_ge = 0
                n_iter = 1000
                for _ in range(n_iter):
                    rng.shuffle(combined)
                    d = abs(combined[:len(a)].mean() - combined[len(a):].mean())
                    if d >= obs_diff:
                        count_ge += 1
                p_val = count_ge / n_iter
                st.metric(f"Mean {g1}", f"${a.mean():.2f}")
                st.metric(f"Mean {g2}", f"${b.mean():.2f}")
                st.metric("Observed Difference", f"${obs_diff:.2f}")
                st.metric("Permutation p-value (1,000 shuffles)",
                          f"{p_val:.4f}" if p_val > 0 else "< 0.001")
                if p_val < 0.05:
                    st.success(f"p={p_val:.4f}  -  Statistically significant at α=0.05")
                else:
                    st.info(f"p={p_val:.4f}  -  Not significant at α=0.05")
        else:
            st.info("Select filters that include at least 2 boroughs for a comparison.")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 5 · CORRELATION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Correlation":
    st.title("🔗 Correlation Analysis")
    show_kpis(df)
    st.markdown("---")

    if df.empty:
        st.warning("No listings match the current filters.")
    else:
        num_cols = ["price", "minimum_nights", "number_of_reviews",
                    "reviews_per_month", "calculated_host_listings_count",
                    "availability_365"]
        # Pearson correlation matrix
        corr = df[num_cols].corr().round(3)
        st.subheader("Pearson Correlation Matrix")
        st.dataframe(corr.style.background_gradient(cmap="RdBu_r", vmin=-1, vmax=1),
                     use_container_width=True)

        # Top pairs
        st.subheader("Top Correlated Pairs")
        pairs = []
        for i, c1 in enumerate(num_cols):
            for c2 in num_cols[i+1:]:
                r = corr.loc[c1, c2]
                pairs.append({"Col A": c1, "Col B": c2, "Pearson r": r,
                               "Abs r": abs(r)})
        pairs_df = (pd.DataFrame(pairs)
                    .sort_values("Abs r", ascending=False)
                    .drop("Abs r", axis=1)
                    .reset_index(drop=True))
        st.dataframe(pairs_df, hide_index=True, use_container_width=True)

        # Scatter
        st.subheader("Scatter Plot")
        c1 = st.selectbox("X axis", num_cols, index=0)
        c2 = st.selectbox("Y axis", num_cols, index=2)
        cap = df[c1].quantile(0.99)
        cap2 = df[c2].quantile(0.99)
        sc = df[(df[c1] <= cap) & (df[c2] <= cap2)][[c1, c2]].sample(min(1000, len(df)))
        st.scatter_chart(sc, x=c1, y=c2, height=380)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 6 · VISUALISATION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Visualisation":
    st.title("🗺 Visualisation")
    show_kpis(df)
    st.markdown("---")

    if df.empty:
        st.warning("No listings match the current filters.")
    else:
        tab1, tab2, tab3, tab4 = st.tabs(
            ["Map", "Box Plot", "Room Type Share", "Median Price Heatmap"])

        with tab1:
            st.subheader("Listings Map  -  Coloured by Price")
            st.caption("Sample of up to 3,000 listings. Blue = budget, Red = high-price (capped at P95).")
            map_df = df[["latitude", "longitude", "price"]].dropna()
            map_df = map_df[map_df["price"] <= map_df["price"].quantile(0.95)]
            if len(map_df) > 3000:
                map_df = map_df.sample(3000, random_state=42)
            st.map(map_df, latitude="latitude", longitude="longitude", size=4)

        with tab2:
            st.subheader("Price by Borough  -  Median & IQR")
            bp = (df.groupby("neighbourhood_group")["price"]
                  .agg(q1=lambda x: x.quantile(0.25),
                       median="median",
                       q3=lambda x: x.quantile(0.75))
                  .sort_values("median", ascending=False)
                  .reset_index())
            bp.columns = ["Borough", "Q1 ($)", "Median ($)", "Q3 ($)"]
            st.dataframe(bp, hide_index=True)
            st.bar_chart(bp.set_index("Borough")[["Q1 ($)", "Median ($)", "Q3 ($)"]],
                         height=320)
            st.caption("Manhattan median price is more than double the Bronx.")

        with tab3:
            st.subheader("Room Type Market Share")
            rt = df["room_type"].value_counts().reset_index()
            rt.columns = ["Room Type", "Count"]
            rt["Share (%)"] = (rt["Count"] / rt["Count"].sum() * 100).round(1)
            st.dataframe(rt, hide_index=True)
            st.bar_chart(rt.set_index("Room Type")["Share (%)"], height=280)
            st.caption("Entire home/apt leads across NYC. Private rooms are common, shared rooms rare.")

        with tab4:
            st.subheader("Median Price  -  Borough x Room Type (USD)")
            pivot = (df.groupby(["neighbourhood_group", "room_type"])["price"]
                     .median().unstack(fill_value=0).round(0).astype(int))
            st.dataframe(pivot.style.background_gradient(cmap="Blues"),
                         use_container_width=True)
            st.caption("Manhattan Entire home ($191) is the most expensive cell; every borough's entire home is 2x its shared room.")

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 7 · INSIGHTS & CONCLUSION
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Insights & Conclusion":
    st.title("💡 Insights & Conclusion")
    show_kpis(df)
    st.markdown("---")

    # ── Price Checker ─────────────────────────────────────────────────────────
    st.subheader("🏷 Price Checker  -  How Does Your Price Compare?")
    st.caption("Enter your listing details to see where you stand vs. comparable listings.")
    pc1, pc2, pc3 = st.columns(3)
    with pc1:
        host_boro = st.selectbox("Your Borough", sorted(df_full["neighbourhood_group"].unique()))
    with pc2:
        host_room = st.selectbox("Your Room Type", sorted(df_full["room_type"].unique()))
    with pc3:
        host_price = st.number_input("Your Nightly Price ($)", 10, 2000, 100)

    comp = df_full[(df_full["neighbourhood_group"] == host_boro) &
                   (df_full["room_type"] == host_room)]["price"]
    if len(comp) > 0:
        med = comp.median()
        pct = (comp <= host_price).mean() * 100
        col1, col2, col3 = st.columns(3)
        col1.metric("Comparable listings", f"{len(comp):,}")
        col2.metric("Market median", f"${med:.0f}")
        col3.metric("Your price percentile", f"{pct:.0f}th")
        if pct < 25:
            st.success("You are in the bottom 25%  -  consider raising your price slightly after getting early reviews.")
        elif pct < 60:
            st.info("Your price is near the market median  -  a competitive position.")
        else:
            st.warning("You are above the 60th percentile  -  make sure your listing stands out with great photos and reviews.")
    else:
        st.info("No comparable listings found for this combination.")

    st.markdown("---")

    # ── Neighbourhood Leaderboard ─────────────────────────────────────────────
    st.subheader("🏆 Neighbourhood Leaderboard  -  Best Value Areas")
    st.caption("Neighbourhoods ranked by: median price (lower = better value), avg reviews, avg availability.")
    lb = (df_full.groupby(["neighbourhood_group", "neighbourhood"])
          .agg(listings=("price", "count"),
               med_price=("price", "median"),
               avg_reviews=("number_of_reviews", "mean"),
               avg_avail=("availability_365", "mean"))
          .reset_index())
    lb = lb[lb["listings"] >= 10]  # at least 10 listings
    lb["value_score"] = ((lb["avg_reviews"] / lb["avg_reviews"].max()) * 50 +
                         (lb["avg_avail"] / 365) * 30 +
                         (1 - lb["med_price"] / lb["med_price"].max()) * 20)
    lb = lb.sort_values("value_score", ascending=False).head(20)
    lb = lb.rename(columns={"neighbourhood_group": "Borough",
                            "neighbourhood": "Neighbourhood",
                            "listings": "Listings",
                            "med_price": "Median Price ($)",
                            "avg_reviews": "Avg Reviews",
                            "avg_avail": "Avg Availability (days)",
                            "value_score": "Value Score"}).round(1)
    st.dataframe(lb, hide_index=True, use_container_width=True)

    st.markdown("---")

    # ── Top 5 Insights ────────────────────────────────────────────────────────
    st.subheader("Top 5 Insights")
    insights = [
        ("1", "#1d4ed8", "Borough is the single biggest price driver",
         "Manhattan median $150 vs Bronx $65 (2.3x). OLS R2=0.453.",
         "Location is the highest-leverage pricing decision for a host."),
        ("2", "#166534", "Room type adds a consistent 2.4x premium",
         "Entire home avg $211 vs shared room $70. Consistent in all 5 boroughs.",
         "Renting a whole flat earns roughly double a shared room everywhere."),
        ("3", "#b45309", "35.8% of listings have zero availability",
         "17,483 of 48,834 listings are calendar-blocked.",
         "The real bookable market is ~31,351 listings - 44% smaller than headline count."),
        ("4", "#7c5cd8", "Reviews and price are nearly uncorrelated (r = -0.05)",
         "Highest-review listings are $46-55 budget rooms near JFK/LGA in Queens.",
         "A lower price with great service builds reviews faster than a higher price."),
        ("5", "#ef4444", "Booking activity doubled year-on-year 2016-2019 (June peaks)",
         "June 2019: 12,594 last-reviews vs June 2018: ~3,100.",
         "Hosts should raise prices 20-30% in June and July to capture peak demand."),
    ]
    for num, color, title, numbers, so_what in insights:
        with st.expander(f"Insight {num}: {title}"):
            st.markdown(f"**Numbers:** {numbers}")
            st.markdown(f"**So what?** {so_what}")

    st.markdown("---")

    # ── Project Answer ────────────────────────────────────────────────────────
    st.subheader("Project Question Answered")
    st.info(
        "**How do borough and room type affect price, and which listings are good value?**\n\n"
        "Borough is the dominant driver - Manhattan median ($150) is 2.3x the Bronx ($65). "
        "Room type adds a consistent multiplier: entire homes cost 2.4x shared rooms in every borough. "
        "Together they explain 45.3% of log(price) variance (OLS R2=0.453). "
        "Good-value listings (price <= $69, 10+ reviews, 90+ days available) are concentrated in "
        "Queens near JFK/LGA ($45-65/night) and Harlem private rooms ($49/night).\n\n"
        "**Most important factor:** Borough (neighbourhood_group) - Kruskal-Wallis eta2=0.14, p<0.0001."
    )

    st.subheader("2 Recommendations")
    st.success("**A  -  New host:** Set price at or below neighbourhood median, then raise 20-30% in June/July. "
               "Early underpricing builds reviews, which drive future bookings.")
    st.warning("**B  -  Platform/regulator:** 17,483 'ghost listings' (availability=0) inflate supply stats. "
               "A 90-day minimum availability policy would reflect real market supply.")
