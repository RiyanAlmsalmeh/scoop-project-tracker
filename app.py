import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

# Page Setup
st.set_page_config(page_title="Scoop Engineering Tracker", page_icon="🏗️", layout="wide")

# Title & Subtitle
st.title("🏗️ Scoop Engineering Consultancy — Advanced Project Portal")
st.caption("Interactive Management Portal with Real-Time Editing, Export & Status Alerts")

# Load Data
@st.cache_data
def load_data():
    df_p = pd.read_excel("Project_Tracking_Tool.xlsx", sheet_name="Project Tracker")
    df_d = pd.read_excel("Project_Tracking_Tool.xlsx", sheet_name="Document Register")
    return df_p, df_d

if "df_projects" not in st.session_state:
    df_p_init, df_d_init = load_data()
    st.session_state.df_projects = df_p_init
    st.session_state.df_docs = df_d_init

df_projects = st.session_state.df_projects
df_docs = st.session_state.df_docs

# 🚨 1. AUTOMATED ALERT NOTIFICATIONS
overdue_projects = df_projects[df_projects["Status"] == "Overdue"]
at_risk_projects = df_projects[df_projects["Status"] == "At Risk"]

if len(overdue_projects) > 0 or len(at_risk_projects) > 0:
    st.error(
        f"🚨 **Attention Required:** {len(overdue_projects)} project(s) are **OVERDUE** "
        f"and {len(at_risk_projects)} project(s) are **AT RISK**! Check details below."
    )
    with st.expander("⚠️ View Alert Details"):
        for _, row in overdue_projects.iterrows():
            st.warning(f"🔴 **{row['Project ID']} - {row['Project Name']}**: Overdue by {abs(row['Days Remaining'])} days! (Client: {row['Client']})")
        for _, row in at_risk_projects.iterrows():
            st.info(f"🟡 **{row['Project ID']} - {row['Project Name']}**: At Risk! Only {row['Days Remaining']} days remaining with high budget spend.")

st.divider()

# Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard Overview", "✏️ Interactive Data Editor", "📂 Document Register", "📄 Report Generator"])

# TAB 1: DASHBOARD OVERVIEW
with tab1:
    st.header("Executive Dashboard")
    
    total_projects = len(df_projects)
    total_allocated = df_projects["Budget Allocated (AED)"].sum()
    total_spent = df_projects["Budget Spent (AED)"].sum()
    utilization = (total_spent / total_allocated) * 100 if total_allocated > 0 else 0
    overdue_count = len(overdue_projects)
    at_risk_count = len(at_risk_projects)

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
        st.subheader("Budget Utilization Breakdown")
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

# ✏️ 2. TAB 2: INTERACTIVE DATA EDITOR
with tab2:
    st.header("✏️ Real-Time Project Editor")
    st.info("Edit project details, budgets, deadlines, or status directly in the grid below. Metrics and charts will update dynamically!")

    edited_df = st.data_editor(
        df_projects,
        num_rows="dynamic",
        use_container_width=True,
        key="project_editor"
    )

    if st.button("💾 Save Changes & Recalculate"):
        # Recalculate remaining budget and % budget used automatically
        edited_df["Remaining Budget (AED)"] = edited_df["Budget Allocated (AED)"] - edited_df["Budget Spent (AED)"]
        edited_df["% Budget Used"] = edited_df["Budget Spent (AED)"] / edited_df["Budget Allocated (AED)"]
        st.session_state.df_projects = edited_df
        st.success("Changes saved and metrics updated successfully!")
        st.rerun()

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

# 📄 3. TAB 4: REPORT GENERATOR
with tab4:
    st.header("📄 Summary Report Generator")
    st.write("Generate a formal summary report of current engineering projects for management or client review.")

    selected_report_proj = st.selectbox("Choose Project to Export", options=["All Projects Summary"] + list(df_projects["Project ID"].unique()))

    if selected_report_proj == "All Projects Summary":
        report_data = df_projects[["Project ID", "Project Name", "Discipline", "Client", "Budget Allocated (AED)", "Budget Spent (AED)", "Status"]]
    else:
        report_data = df_projects[df_projects["Project ID"] == selected_report_proj][["Project ID", "Project Name", "Discipline", "Client", "Budget Allocated (AED)", "Budget Spent (AED)", "Status"]]

    st.dataframe(report_data, use_container_width=True, hide_index=True)

    # Export Executive Summary Report
    csv_buffer = BytesIO()
    report_data.to_csv(csv_buffer, index=False)
    csv_bytes = csv_buffer.getvalue()

    st.download_button(
        label="📥 Download Executive Summary Report",
        data=csv_bytes,
        file_name=f"Scoop_Consultancy_Report_{selected_report_proj}.csv",
        mime="text/csv"
    )
