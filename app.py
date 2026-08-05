import streamlit as st
import pandas as pd
import plotly.express as px

# Page Setup
st.set_page_config(page_title="Scoop Engineering Tracker", page_icon="🏗️", layout="wide")

st.title("🏗️ Scoop Engineering Consultancy — Project Tracker")
st.caption("Interactive Web-Based Project & Document Management System")

# Load Data
@st.cache_data
def load_data():
    df_p = pd.read_excel("Project_Tracking_Tool.xlsx", sheet_name="Project Tracker")
    df_d = pd.read_excel("Project_Tracking_Tool.xlsx", sheet_name="Document Register")
    return df_p, df_d

df_projects, df_docs = load_data()

# Navigation Tabs
tab1, tab2, tab3 = st.tabs(["📊 Dashboard Overview", "📋 Project Tracker", "📂 Document Register"])

# TAB 1: DASHBOARD OVERVIEW
with tab1:
    st.header("Executive Dashboard")
    
    total_projects = len(df_projects)
    total_allocated = df_projects["Budget Allocated (AED)"].sum()
    total_spent = df_projects["Budget Spent (AED)"].sum()
    utilization = (total_spent / total_allocated) * 100 if total_allocated > 0 else 0
    overdue_count = len(df_projects[df_projects["Status"] == "Overdue"])
    at_risk_count = len(df_projects[df_projects["Status"] == "At Risk"])

    # KPI Metrics Cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Active Projects", total_projects)
    col2.metric("Total Budget Allocated", f"{total_allocated:,.0f} AED")
    col3.metric("Total Budget Spent", f"{total_spent:,.0f} AED", delta=f"{utilization:.1f}% Used")
    col4.metric("Flagged Projects", f"{overdue_count + at_risk_count}", delta=f"{overdue_count} Overdue | {at_risk_count} At Risk", delta_color="inverse")

    st.divider()

    # Visualizations
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Budget Utilization by Project")
        fig_budget = px.bar(
            df_projects, 
            x="Project ID", 
            y=["Budget Spent (AED)", "Remaining Budget (AED)"], 
            barmode="stack",
            color_discrete_sequence=["#FF4B4B", "#00C853"]
        )
        st.plotly_chart(fig_budget, use_container_width=True)

    with c2:
        st.subheader("Project Status Distribution")
        fig_status = px.pie(
            df_projects, 
            names="Status", 
            color="Status",
            color_discrete_map={"On Track": "#00C853", "At Risk": "#FFA000", "Overdue": "#D32F2F"}
        )
        st.plotly_chart(fig_status, use_container_width=True)

# TAB 2: PROJECT TRACKER
with tab2:
    st.header("Project Tracker Table")
    
    col_f1, col_f2 = st.columns(2)
    selected_discipline = col_f1.multiselect("Filter by Discipline", options=df_projects["Discipline"].unique(), default=df_projects["Discipline"].unique())
    selected_status = col_f2.multiselect("Filter by Status", options=df_projects["Status"].unique(), default=df_projects["Status"].unique())

    filtered_df = df_projects[
        (df_projects["Discipline"].isin(selected_discipline)) & 
        (df_projects["Status"].isin(selected_status))
    ]

    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

# TAB 3: DOCUMENT REGISTER
with tab3:
    st.header("Document Register & Filing")
    
    selected_proj = st.selectbox("Select Project ID", options=["All"] + list(df_docs["Project ID"].unique()))
    
    filtered_docs = df_docs if selected_proj == "All" else df_docs[df_docs["Project ID"] == selected_proj]
    st.dataframe(filtered_docs, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("📤 Upload New Project File")
    uploaded_file = st.file_uploader("Choose a drawing or report file (PDF, DWG, XLSX)", type=["pdf", "dwg", "xlsx"])
    if uploaded_file is not None:
        st.success(f"File '{uploaded_file.name}' uploaded successfully!")