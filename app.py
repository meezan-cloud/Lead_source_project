import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ===============================

# 🎨 PAGE CONFIG

# ===============================

st.set_page_config(page_title="Lead Dashboard", layout="wide")

# ===============================

# 📊 TITLE

# ===============================

st.title("📊 Lead Source Performance Dashboard")

# ===============================

# 📂 LOAD DATA

# ===============================

leads = pd.read_csv("leads.csv")
funnel = pd.read_csv("funnel.csv")
cost = pd.read_csv("marketing_cost.csv")

# Merge datasets

df = pd.merge(leads, funnel, on="Lead_ID")

# ===============================

# 🔍 SIDEBAR FILTER

# ===============================

st.sidebar.header("🔍 Filter")

selected_city = st.sidebar.selectbox(
"Select City",
["All"] + sorted(df["City"].unique())
)

# Apply filter

if selected_city == "All":
	filtered_df = df
else:
	filtered_df = df[df["City"] == selected_city]

# Show selected city

st.write(f"📍 Selected City: **{selected_city}**")

# ===============================

# 📈 CALCULATIONS (FIXED)

# ===============================

lead_count = filtered_df.groupby("Lead_Source")["Lead_ID"].count()

enrollments = filtered_df[filtered_df["Enrolled"]=="Yes"] .groupby("Lead_Source")["Lead_ID"].count()

# Fix missing values

enrollments = enrollments.reindex(lead_count.index, fill_value=0)

conversion = enrollments / lead_count

# Combine data

channel_stats = pd.DataFrame({
"Leads": lead_count,
"Enrollments": enrollments
}).reset_index()

analysis = pd.merge(channel_stats, cost, left_on="Lead_Source", right_on="Channel")

# Avoid division by zero

analysis["Cost_per_Enrollment"] = analysis.apply(
lambda x: x["Monthly_Cost"] / x["Enrollments"] if x["Enrollments"] != 0 else 0,
axis=1
)

# ===============================

# 📌 KPIs

# ===============================

st.subheader("📌 Key Metrics")

col1, col2, col3 = st.columns(3)

total_leads = filtered_df.shape[0]
total_enrollments = filtered_df[filtered_df["Enrolled"]=="Yes"].shape[0]
conversion_rate = (total_enrollments / total_leads) * 100 if total_leads != 0 else 0

col1.metric("Total Leads", total_leads)
col2.metric("Total Enrollments", total_enrollments)
col3.metric("Conversion Rate", f"{conversion_rate:.2f}%")

# ===============================

# 📊 LEADS CHART

# ===============================

st.subheader("📊 Leads per Channel")

fig1, ax1 = plt.subplots()
lead_count.plot(kind='bar', ax=ax1)
plt.xticks(rotation=45)
st.pyplot(fig1)

# ===============================

# 📊 CONVERSION CHART

# ===============================

st.subheader("📊 Conversion Rate by Channel")

fig2, ax2 = plt.subplots()
conversion.plot(kind='bar', ax=ax2)
plt.xticks(rotation=45)
st.pyplot(fig2)

# ===============================

# 💰 COST CHART

# ===============================

st.subheader("💰 Cost per Enrollment")

fig3, ax3 = plt.subplots()
analysis.set_index("Lead_Source")["Cost_per_Enrollment"].plot(kind='bar', ax=ax3)
plt.xticks(rotation=45)
st.pyplot(fig3)

# ===============================

# 🏙️ CITY ANALYSIS TABLE

# ===============================

st.subheader("🏙️ City-wise Analysis")

city_analysis = pd.DataFrame({
"Leads": filtered_df.groupby(["City", "Lead_Source"])["Lead_ID"].count(),
"Enrollments": filtered_df[filtered_df["Enrolled"]=="Yes"] 
.groupby(["City", "Lead_Source"])["Lead_ID"].count()
}).reset_index()

# Fix missing values

city_analysis["Enrollments"] = city_analysis["Enrollments"].fillna(0)
city_analysis["Conversion_Rate"] = city_analysis["Enrollments"] / city_analysis["Leads"]

st.dataframe(city_analysis)

# ===============================

# 🧠 INSIGHTS

# ===============================

st.subheader("🧠 Insights")

best_channel = analysis.loc[analysis["Cost_per_Enrollment"].idxmin()]
worst_channel = analysis.loc[analysis["Cost_per_Enrollment"].idxmax()]

st.success(f"✅ Best Channel: {best_channel['Lead_Source']} (₹{best_channel['Cost_per_Enrollment']:.2f})")
st.error(f"❌ Worst Channel: {worst_channel['Lead_Source']} (₹{worst_channel['Cost_per_Enrollment']:.2f})")

st.info("💡 Recommendation: Focus more budget on high-performing channels and reduce spending on low-performing ones.")

# ===============================

# 📥 DOWNLOAD BUTTON

# ===============================

st.subheader("📥 Download Report")

csv = analysis.to_csv(index=False).encode('utf-8')

st.download_button(
label="Download Analysis CSV",
data=csv,
file_name='analysis_report.csv',
mime='text/csv'
)
