from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import streamlit as st

st.set_page_config(
    page_title="E-Commerce Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

sns.set_theme(style="whitegrid")

DATA_PATH = Path(__file__).resolve().parent / "main_data.csv"


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(
        path,
        parse_dates=[
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    )
    return df


if not DATA_PATH.exists():
    st.error(
        f"File `{DATA_PATH.name}` tidak ditemukan di `{DATA_PATH.parent}`. "
        "Jalankan `notebook.ipynb` terlebih dahulu hingga tahap Cleaning Data."
    )
    st.stop()

all_df = load_data(DATA_PATH)

min_date = all_df["order_purchase_timestamp"].min().date()
max_date = all_df["order_purchase_timestamp"].max().date()
default_start = max(min_date, pd.Timestamp("2017-01-01").date())
default_end = min(max_date, pd.Timestamp("2018-08-31").date())

# --- Sidebar Filter ---
with st.sidebar:
    st.title("Filter Analisis")
    st.caption("E-Commerce Public Dataset (Delivered Orders)")

    date_input = st.date_input(
        "Rentang Tanggal Pembelian",
        value=(default_start, default_end),
        min_value=min_date,
        max_value=max_date,
    )
    if not (isinstance(date_input, tuple) and len(date_input) == 2):
        st.info("Pilih tanggal awal dan akhir untuk menampilkan data.")
        st.stop()
    start_date, end_date = date_input

    all_states = sorted(all_df["customer_state"].dropna().unique().tolist())
    selected_states = st.multiselect(
        "Negara Bagian (State)",
        options=all_states,
        default=[],
        placeholder="Semua negara bagian",
    )

    all_cats = sorted(all_df["product_category_name_english"].dropna().unique().tolist())
    selected_cats = st.multiselect(
        "Kategori Produk",
        options=all_cats,
        default=[],
        placeholder="Semua kategori produk",
    )

# --- Terapkan Filter ---
mask = (
    (all_df["order_purchase_timestamp"].dt.date >= start_date)
    & (all_df["order_purchase_timestamp"].dt.date <= end_date)
)
if selected_states:
    mask &= all_df["customer_state"].isin(selected_states)
if selected_cats:
    mask &= all_df["product_category_name_english"].isin(selected_cats)

filtered_df = all_df.loc[mask].copy()
if filtered_df.empty:
    st.warning("Tidak ada data yang cocok dengan kombinasi filter saat ini. Coba longgarkan filter.")
    st.stop()

orders_level = filtered_df.drop_duplicates(subset=["order_id"]).copy()

# --- Header & KPI Row ---
st.title("E-Commerce Performance & Customer Analytics")
st.caption(
    f"Periode aktif: **{start_date.strftime('%d %b %Y')}** – **{end_date.strftime('%d %b %Y')}** "
    f"| Menampilkan **{len(orders_level):,}** pesanan unik dari **{filtered_df['customer_unique_id'].nunique():,}** pelanggan."
)

total_orders = orders_level["order_id"].nunique()
total_revenue = filtered_df["item_revenue"].sum()
aov = total_revenue / total_orders if total_orders > 0 else 0
avg_review = orders_level["review_score"].mean()
late_rate = orders_level["is_late"].mean() * 100

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Pesanan", f"{total_orders:,}")
col2.metric("Total Revenue", f"R$ {total_revenue:,.0f}")
col3.metric("Avg Order Value", f"R$ {aov:,.2f}")
col4.metric("Avg Review Score", f"{avg_review:.2f} / 5" if pd.notna(avg_review) else "-")
col5.metric("Late Delivery Rate", f"{late_rate:.1f}%")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Tren & Kategori",
        "Pengiriman & Ulasan",
        "Pembayaran & State",
        "RFM & Geospasial",
    ]
)

# --- TAB 1: Tren & Kategori ---
with tab1:
    monthly_df = (
        filtered_df.resample("ME", on="order_purchase_timestamp")
        .agg(total_orders=("order_id", "nunique"), total_revenue=("item_revenue", "sum"))
        .reset_index()
    )
    cat_df = (
        filtered_df.groupby("product_category_name_english", as_index=False)
        .agg(total_revenue=("item_revenue", "sum"), total_orders=("order_id", "nunique"))
        .sort_values("total_revenue", ascending=False)
        .head(10)
        .sort_values("total_revenue", ascending=True)
    )

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Tren Pendapatan Bulanan")
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        ax.plot(
            monthly_df["order_purchase_timestamp"],
            monthly_df["total_revenue"] / 1_000,
            marker="o",
            linewidth=2.3,
            color="#0F766E",
        )
        ax.set_ylabel("Revenue (Ribu BRL)")
        ax.set_ylim(0, max(1, (monthly_df["total_revenue"].max() / 1_000) * 1.2))
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}K"))
        plt.xticks(rotation=30, ha="right", fontsize=8.5)
        sns.despine(ax=ax)
        plt.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    with c2:
        st.subheader("Top 10 Kategori Produk (Revenue)")
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        colors = ["#0F766E" if i == len(cat_df) - 1 else "#94A3B8" for i in range(len(cat_df))]
        bars = ax.barh(cat_df["product_category_name_english"], cat_df["total_revenue"] / 1_000, color=colors)
        ax.set_xlabel("Revenue (Ribu BRL)")
        ax.set_xlim(0, max(1, (cat_df["total_revenue"].max() / 1_000) * 1.25))
        for bar in bars:
            w = bar.get_width()
            ax.text(w + (ax.get_xlim()[1] * 0.015), bar.get_y() + bar.get_height() / 2, f"R$ {w:,.0f}K", va="center", fontsize=8)
        sns.despine(ax=ax)
        plt.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

# --- TAB 2: Pengiriman & Ulasan ---
with tab2:
    review_deliv = orders_level.dropna(subset=["review_score", "delivery_delay_days"]).copy()
    if review_deliv.empty:
        st.info("Data ulasan/pengiriman tidak tersedia untuk filter ini.")
    else:
        bins = [-np.inf, -8, 0, 3, 7, np.inf]
        labels = [
            "Sangat Awal (>7 hari)",
            "Tepat Waktu (0-7 hari awal)",
            "Terlambat 1-3 hari",
            "Terlambat 4-7 hari",
            "Terlambat >7 hari",
        ]

        review_deliv["delay_bin"] = pd.cut(review_deliv["delivery_delay_days"], bins=bins, labels=labels)
        delay_grp = (
            review_deliv.groupby("delay_bin", observed=False)
            .agg(total_orders=("order_id", "count"), avg_score=("review_score", "mean"))
            .reset_index()
        )

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Rata-rata Skor Ulasan vs Ketepatan Kirim")
            fig, ax = plt.subplots(figsize=(7.5, 4.5))
            palette = ["#0F766E", "#14B8A6", "#F59E0B", "#EA580C", "#DC2626"]
            bars = ax.bar(delay_grp["delay_bin"].astype(str), delay_grp["avg_score"].fillna(0), color=palette)
            ax.set_ylim(0, 5.4)
            ax.set_ylabel("Rata-rata Review Score (1–5)")
            plt.xticks(rotation=18, ha="right", fontsize=8.5)
            for bar, cnt in zip(bars, delay_grp["total_orders"]):
                h = bar.get_height()
                if cnt > 0:
                    ax.text(bar.get_x() + bar.get_width() / 2, h + 0.1, f"{h:.2f}\n(n={cnt:,})", ha="center", fontsize=8)
            sns.despine(ax=ax)
            plt.tight_layout()
            st.pyplot(fig, width="stretch")
            plt.close(fig)

        with c2:
            st.subheader("Distribusi Rating: Tepat Waktu vs Terlambat")
            dist_df = (
                pd.crosstab(
                    review_deliv["is_late"].map({False: "Tepat Waktu", True: "Terlambat"}),
                    review_deliv["review_score"].astype(int),
                    normalize="index",
                )
                * 100
            )
            fig, ax = plt.subplots(figsize=(7.5, 4.5))
            score_palette = {1: "#DC2626", 2: "#F97316", 3: "#EAB308", 4: "#84CC16", 5: "#0F766E"}
            dist_df.plot(
                kind="barh",
                stacked=True,
                color=[score_palette.get(c, "#94A3B8") for c in dist_df.columns],
                ax=ax,
                edgecolor="white",
            )
            ax.set_xlim(0, 100)
            ax.set_xlabel("Persentase Pesanan (%)")
            ax.set_ylabel("")
            ax.legend(title="Rating", loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=5)
            sns.despine(ax=ax)
            plt.tight_layout()
            st.pyplot(fig, width="stretch")
            plt.close(fig)

# --- TAB 3: Pembayaran & State ---
with tab3:
    pay_grp = (
        orders_level.dropna(subset=["primary_payment_type", "order_payment_total"])
        .groupby("primary_payment_type", as_index=False)
        .agg(
            total_orders=("order_id", "count"),
            avg_payment=("order_payment_total", "mean"),
        )
        .sort_values("total_orders", ascending=True)
    )
    state_grp = (
        filtered_df.groupby("customer_state", as_index=False)
        .agg(
            unique_customers=("customer_unique_id", "nunique"),
            total_revenue=("item_revenue", "sum"),
        )
        .sort_values("total_revenue", ascending=False)
        .head(10)
        .sort_values("total_revenue", ascending=True)
    )

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Pesanan per Metode Pembayaran")
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        colors = ["#0F766E" if i == len(pay_grp) - 1 else "#94A3B8" for i in range(len(pay_grp))]
        bars = ax.barh(pay_grp["primary_payment_type"], pay_grp["total_orders"], color=colors)
        ax.set_xlabel("Jumlah Pesanan Unik")
        ax.set_xlim(0, max(1, pay_grp["total_orders"].max() * 1.32))
        for bar, avg_p in zip(bars, pay_grp["avg_payment"]):
            w = bar.get_width()
            ax.text(w + ax.get_xlim()[1] * 0.015, bar.get_y() + bar.get_height() / 2, f"{w:,.0f} (avg R$ {avg_p:,.0f})", va="center", fontsize=8)
        sns.despine(ax=ax)
        plt.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    with c2:
        st.subheader("Top 10 Negara Bagian (Revenue)")
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        colors = ["#0F766E" if i == len(state_grp) - 1 else "#94A3B8" for i in range(len(state_grp))]
        bars = ax.barh(state_grp["customer_state"], state_grp["total_revenue"] / 1_000, color=colors)
        ax.set_xlabel("Total Revenue (Ribu BRL)")
        ax.set_xlim(0, max(1, (state_grp["total_revenue"].max() / 1_000) * 1.38))
        for bar, cust in zip(bars, state_grp["unique_customers"]):
            w = bar.get_width()
            ax.text(w + ax.get_xlim()[1] * 0.015, bar.get_y() + bar.get_height() / 2, f"R$ {w:,.0f}K ({cust:,} pelanggan)", va="center", fontsize=8)
        sns.despine(ax=ax)
        plt.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

# --- TAB 4: RFM & Geospasial ---
with tab4:
    snapshot_date = filtered_df["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    rfm = (
        filtered_df.groupby("customer_unique_id", as_index=False)
        .agg(
            last_purchase=("order_purchase_timestamp", "max"),
            frequency=("order_id", "nunique"),
            monetary=("item_revenue", "sum"),
        )
    )
    rfm["recency"] = (snapshot_date - rfm["last_purchase"]).dt.days

    if len(rfm) >= 4:
        rfm["r_score"] = pd.qcut(rfm["recency"].rank(method="first"), q=4, labels=[4, 3, 2, 1]).astype(int)
        rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)
        rfm["f_score"] = np.select([rfm["frequency"] == 1, rfm["frequency"] == 2], [1, 2], default=3)

        def assign_segment(row):
            if row["f_score"] >= 2 and row["r_score"] >= 3 and row["m_score"] >= 3:
                return "Champions"
            if row["f_score"] >= 2:
                return "Loyal Repeaters"
            if row["r_score"] >= 3 and row["m_score"] == 4:
                return "High-Value One-Time"
            if row["r_score"] >= 3:
                return "Recent Customers"
            if row["m_score"] >= 3:
                return "At Risk (High Value)"
            return "Hibernating"

        rfm["segment"] = rfm.apply(assign_segment, axis=1)
        rfm_summary = (
            rfm.groupby("segment", as_index=False)
            .agg(
                Pelanggan=("customer_unique_id", "count"),
                Avg_Recency_Hari=("recency", "mean"),
                Avg_Frequency=("frequency", "mean"),
                Avg_Monetary_BRL=("monetary", "mean"),
            )
            .sort_values("Pelanggan", ascending=False)
        )

        st.subheader("Segmentasi Pelanggan RFM (Non-ML Manual Grouping)")
        fig, ax = plt.subplots(figsize=(10, 4))
        seg_plot = rfm_summary.sort_values("Pelanggan", ascending=True)
        seg_colors = ["#0F766E" if s in ["Champions", "Loyal Repeaters"] else "#94A3B8" for s in seg_plot["segment"]]
        ax.barh(seg_plot["segment"], seg_plot["Pelanggan"], color=seg_colors)
        ax.set_xlabel("Jumlah Pelanggan Unik")
        sns.despine(ax=ax)
        plt.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

        st.dataframe(rfm_summary, width="stretch", hide_index=True)
    else:
        st.info("Perlu minimal 4 pelanggan unik untuk menghitung kuantil RFM.")

    st.subheader("Peta Sebaran Pelanggan per Negara Bagian")
    geo_state = (
        filtered_df.dropna(subset=["customer_lat", "customer_lng"])
        .groupby("customer_state", as_index=False)
        .agg(
            lat=("customer_lat", "median"),
            lon=("customer_lng", "median"),
            Pelanggan=("customer_unique_id", "nunique"),
            Revenue_BRL=("item_revenue", "sum"),
            Late_Rate_Pct=("is_late", lambda s: s.mean() * 100),
        )
    )
    if not geo_state.empty:
        geo_state["size_px"] = np.sqrt(geo_state["Pelanggan"]) * 900
        st.map(geo_state, latitude="lat", longitude="lon", size="size_px", color="#0F766E")
        st.dataframe(
            geo_state.drop(columns=["lat", "lon", "size_px"]).sort_values("Revenue_BRL", ascending=False),
            width="stretch",
            hide_index=True,
        )
