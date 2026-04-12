import streamlit as st
import pandas as pd
import plotly.express as px

# 1. KONFIGURASI HALAMAN
st.set_page_config(page_title="IGD Performance Dashboard", layout="wide")

# 2. LOAD DATA
@st.cache_data
def load_data():
    df = pd.read_csv('data_igd_6bulan.csv')
    df['Arrival_Time'] = pd.to_datetime(df['Arrival_Time'], format='%d/%m/%Y %H:%M')
    return df

try:
    df = load_data()

    # 3. SIDEBAR (FILTER)
    st.sidebar.header("Filter Data")
    triage_filter = st.sidebar.multiselect(
        "Pilih Kategori Triage:",
        options=df["Triage_Category"].unique(),
        default=df["Triage_Category"].unique()
    )

    # Filter data berdasarkan pilihan
    df_selection = df[df["Triage_Category"].isin(triage_filter)]

    # 4. HEADER
    st.title("🏥 IGD Performance Monitor")
    st.markdown("Monitor real-time indikator kinerja IGD untuk mendukung keputusan manajerial.")
    st.divider()

    # 5. KEY PERFORMANCE INDICATORS (KPI)
    col1, col2, col3, col4 = st.columns(4)
    total_patients = len(df_selection)
    avg_wait = round(df_selection["Waiting_Time_Mins"].mean(), 1)
    avg_los = round(df_selection["LOS_Hours"].mean(), 1)
    total_revenue = f"Rp{df_selection['Service_Cost'].sum():,.0f}"

    with col1:
        st.metric("Total Pasien", f"{total_patients}")
    with col2:
        st.metric("Avg Waiting Time", f"{avg_wait} Min")
    with col3:
        st.metric("Avg LOS", f"{avg_los} Hours")
    with col4:
        st.metric("Total Revenue", total_revenue)

    st.divider()

    # 6. VISUALISASI UTAMA (TRIAGE & DISPOSITION)
    col_left, col_right = st.columns(2)

    with col_left:
        fig_triage = px.pie(
            df_selection, names="Triage_Category", 
            title="<b>Komposisi Triage</b>",
            color="Triage_Category",
            color_discrete_map={'Merah':'#ff4b4b', 'Kuning':'#ffa500', 'Hijau':'#28a745'}
        )
        st.plotly_chart(fig_triage, use_container_width=True)

    with col_right:
        fig_disp = px.bar(
            df_selection.groupby("Disposition").size().reset_index(name='Counts'),
            x="Disposition", y="Counts",
            title="<b>Status Akhir Pasien (Disposition)</b>",
            color="Disposition",
            template="plotly_white"
        )
        st.plotly_chart(fig_disp, use_container_width=True)

    # 7. ANALISIS LANJUTAN (LOS & REVENUE)
    st.divider()
    st.subheader("📊 Analisis Efisiensi & Finansial")
    col_a, col_b = st.columns(2)

    with col_a:
        # Rata-rata LOS per Kategori Triage
        fig_los = px.bar(
            df_selection.groupby("Triage_Category")["LOS_Hours"].mean().reset_index(),
            x="Triage_Category", y="LOS_Hours",
            title="<b>Rata-rata LOS per Kategori (Jam)</b>",
            color="Triage_Category",
            color_discrete_map={'Merah':'#ff4b4b', 'Kuning':'#ffa500', 'Hijau':'#28a745'},
            template="plotly_white"
        )
        st.plotly_chart(fig_los, use_container_width=True)

    with col_b:
        # Total Revenue per Kategori Triage
        fig_rev = px.bar(
            df_selection.groupby("Triage_Category")["Service_Cost"].sum().reset_index(),
            x="Triage_Category", y="Service_Cost",
            title="<b>Total Revenue per Kategori Triage</b>",
            color="Triage_Category",
            color_discrete_map={'Merah':'#ff4b4b', 'Kuning':'#ffa500', 'Hijau':'#28a745'},
            template="plotly_white"
        )
        st.plotly_chart(fig_rev, use_container_width=True)

    # 8. TREN WAKTU
    st.divider()
    st.subheader("📈 Tren Kunjungan Pasien")
    df_trend = df_selection.set_index("Arrival_Time").resample("W").size().reset_index(name="Patient_Count")
    fig_trend = px.line(
        df_trend, x="Arrival_Time", y="Patient_Count",
        title="<b>Jumlah Pasien per Minggu</b>",
        markers=True
    )
    st.plotly_chart(fig_trend, use_container_width=True)

    # 9. DATA TABLE
    with st.expander("🔍 Lihat Detail Data Mentah"):
        st.dataframe(df_selection)

except Exception as e:
    st.error(f"Error memproses data. Pastikan file CSV ada. Detail: {e}")