"""
CloudMart Resource Tagging - Cost Governance Simulator
Streamlit Dashboard implementing Task Sets 4 & 5
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import StringIO

# Page configuration
st.set_page_config(
    page_title="CloudMart Tagging Dashboard",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Data loading function with caching
@st.cache_data
def load_data():
    """Load the CloudMart resource tagging dataset"""
    try:
        df = pd.read_csv("cloudmart_resource_tagging.csv")
        return df
    except FileNotFoundError:
        st.error("❌ Error: cloudmart_resource_tagging.csv not found!")
        st.stop()

# Calculate tag completeness score
def calculate_completeness(df):
    """Calculate tag completeness score for each resource"""
    tag_fields = ["Department", "Project", "Environment", "Owner", "CostCenter", "CreatedBy"]
    df["TagCompletenessScore"] = df[tag_fields].notna().sum(axis=1)
    return df

# Load original data
df_original = load_data()
df_original = calculate_completeness(df_original)

# Initialize session state for remediation
if 'df_remediated' not in st.session_state:
    st.session_state.df_remediated = df_original.copy()
if 'remediation_applied' not in st.session_state:
    st.session_state.remediation_applied = False

# Header
st.markdown('<div class="main-header">☁️ CloudMart Resource Tagging Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Cost Governance & Tagging Compliance Simulator</div>', unsafe_allow_html=True)

# Sidebar filters (Task 4.5)
with st.sidebar:
    st.header("🔍 Filters")
    st.markdown("---")
    
    # Service filter
    services = sorted(df_original["Service"].dropna().unique())
    service_filter = st.multiselect(
        "Service",
        options=services,
        default=[],
        help="Filter by cloud service type"
    )
    
    # Region filter
    regions = sorted(df_original["Region"].dropna().unique())
    region_filter = st.multiselect(
        "Region",
        options=regions,
        default=[],
        help="Filter by AWS region"
    )
    
    # Department filter
    departments = sorted(df_original["Department"].dropna().unique())
    dept_filter = st.multiselect(
        "Department",
        options=departments,
        default=[],
        help="Filter by department"
    )
    
    # Environment filter
    environments = sorted(df_original["Environment"].dropna().unique())
    env_filter = st.multiselect(
        "Environment",
        options=environments,
        default=[],
        help="Filter by environment (Prod/Dev/Test)"
    )
    
    st.markdown("---")
    st.info("💡 **Tip:** Use filters to drill down into specific segments of your cloud resources.")

# Apply filters to dataframe
df_filtered = df_original.copy()

if service_filter:
    df_filtered = df_filtered[df_filtered["Service"].isin(service_filter)]
if region_filter:
    df_filtered = df_filtered[df_filtered["Region"].isin(region_filter)]
if dept_filter:
    df_filtered = df_filtered[df_filtered["Department"].isin(dept_filter)]
if env_filter:
    df_filtered = df_filtered[df_filtered["Environment"].isin(env_filter)]

# Check if filters resulted in empty dataset
if len(df_filtered) == 0:
    st.warning("⚠️ No resources match the selected filters. Please adjust your filter criteria.")
    st.stop()

# Main content tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview", 
    "🏢 By Department", 
    "🔧 By Service", 
    "🌍 By Environment",
    "🔄 Remediation",
    "📥 Export Data"
])

# TAB 1: OVERVIEW (Task 4.1)
with tab1:
    st.header("📊 Tagging Compliance Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total_resources = len(df_filtered)
    untagged_count = (df_filtered["Tagged"] == "No").sum()
    tagged_count = (df_filtered["Tagged"] == "Yes").sum()
    untagged_pct = (untagged_count / total_resources * 100) if total_resources > 0 else 0
    
    total_cost = df_filtered["MonthlyCostUSD"].sum()
    untagged_cost = df_filtered[df_filtered["Tagged"] == "No"]["MonthlyCostUSD"].sum()
    tagged_cost = df_filtered[df_filtered["Tagged"] == "Yes"]["MonthlyCostUSD"].sum()
    untagged_cost_pct = (untagged_cost / total_cost * 100) if total_cost > 0 else 0
    
    with col1:
        st.metric(
            label="Total Resources",
            value=f"{total_resources:,}",
            help="Total number of cloud resources"
        )
    
    with col2:
        st.metric(
            label="Untagged Resources",
            value=f"{untagged_count:,}",
            delta=f"{untagged_pct:.1f}%",
            delta_color="inverse",
            help="Resources without proper tagging"
        )
    
    with col3:
        st.metric(
            label="Total Monthly Cost",
            value=f"${total_cost:,.2f}",
            help="Total monthly cloud spend"
        )
    
    with col4:
        st.metric(
            label="Untagged Cost",
            value=f"${untagged_cost:,.2f}",
            delta=f"{untagged_cost_pct:.1f}%",
            delta_color="inverse",
            help="Monthly cost of untagged resources"
        )
    
    st.markdown("---")
    
    # Task 4.1: Pie chart of tagged vs untagged resources
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Resource Count: Tagged vs Untagged")
        tagged_counts = df_filtered["Tagged"].value_counts().reset_index()
        tagged_counts.columns = ["Status", "Count"]
        
        fig_tagged = px.pie(
            tagged_counts,
            names="Status",
            values="Count",
            title="Tagging Status Distribution",
            color="Status",
            color_discrete_map={"Yes": "#2ecc71", "No": "#e74c3c"},
            hole=0.4
        )
        fig_tagged.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_tagged, use_container_width=True)
    
    with col2:
        st.subheader("Cost Distribution: Tagged vs Untagged")
        cost_by_tagged = df_filtered.groupby("Tagged")["MonthlyCostUSD"].sum().reset_index()
        cost_by_tagged.columns = ["Status", "Cost"]
        
        fig_cost = px.pie(
            cost_by_tagged,
            names="Status",
            values="Cost",
            title="Cost by Tagging Status",
            color="Status",
            color_discrete_map={"Yes": "#2ecc71", "No": "#e74c3c"},
            hole=0.4
        )
        fig_cost.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_cost, use_container_width=True)
    
    # Tag completeness distribution
    st.subheader("Tag Completeness Score Distribution")
    completeness_dist = df_filtered["TagCompletenessScore"].value_counts().sort_index().reset_index()
    completeness_dist.columns = ["Score", "Count"]
    
    fig_completeness = px.bar(
        completeness_dist,
        x="Score",
        y="Count",
        title="Distribution of Tag Completeness Scores (0-6)",
        labels={"Score": "Tag Completeness Score", "Count": "Number of Resources"},
        color="Score",
        color_continuous_scale="RdYlGn"
    )
    st.plotly_chart(fig_completeness, use_container_width=True)

# TAB 2: BY DEPARTMENT (Task 4.2)
with tab2:
    st.header("🏢 Department Analysis")
    
    # Task 4.2: Bar chart - cost per department by tagging status
    dept_cost = df_filtered.groupby(["Department", "Tagged"])["MonthlyCostUSD"].sum().reset_index()
    
    fig_dept = px.bar(
        dept_cost,
        x="Department",
        y="MonthlyCostUSD",
        color="Tagged",
        title="Monthly Cost by Department and Tagging Status",
        labels={"MonthlyCostUSD": "Monthly Cost (USD)", "Tagged": "Tagging Status"},
        barmode="group",
        color_discrete_map={"Yes": "#2ecc71", "No": "#e74c3c"},
        text_auto='.2s'
    )
    fig_dept.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_dept, use_container_width=True)
    
    # Department summary table
    st.subheader("Department Summary Statistics")
    dept_summary = df_filtered.groupby("Department").agg({
        "ResourceID": "count",
        "MonthlyCostUSD": "sum",
        "Tagged": lambda x: (x == "No").sum()
    }).rename(columns={
        "ResourceID": "Total Resources",
        "MonthlyCostUSD": "Total Cost",
        "Tagged": "Untagged Count"
    })
    dept_summary["Untagged %"] = (dept_summary["Untagged Count"] / dept_summary["Total Resources"] * 100).round(2)
    dept_summary["Total Cost"] = dept_summary["Total Cost"].apply(lambda x: f"${x:,.2f}")
    dept_summary = dept_summary.sort_values("Untagged Count", ascending=False)
    
    st.dataframe(dept_summary, use_container_width=True)
    
    # Identify department with most untagged cost
    untagged_by_dept = df_filtered[df_filtered["Tagged"] == "No"].groupby("Department")["MonthlyCostUSD"].sum().sort_values(ascending=False)
    if len(untagged_by_dept) > 0:
        st.info(f"🎯 **Department with highest untagged cost:** {untagged_by_dept.index[0]} (${untagged_by_dept.iloc[0]:,.2f}/month)")

# TAB 3: BY SERVICE (Task 4.3)
with tab3:
    st.header("🔧 Service Analysis")
    
    # Task 4.3: Horizontal bar chart - total cost per service
    service_cost = df_filtered.groupby("Service")["MonthlyCostUSD"].sum().sort_values(ascending=True).reset_index()
    
    fig_service = px.bar(
        service_cost,
        x="MonthlyCostUSD",
        y="Service",
        title="Total Monthly Cost by Service",
        labels={"MonthlyCostUSD": "Monthly Cost (USD)", "Service": "Cloud Service"},
        orientation='h',
        color="MonthlyCostUSD",
        color_continuous_scale="Blues",
        text_auto='.2s'
    )
    fig_service.update_layout(showlegend=False)
    st.plotly_chart(fig_service, use_container_width=True)
    
    # Service tagging compliance
    st.subheader("Service Tagging Compliance")
    service_tagging = df_filtered.groupby(["Service", "Tagged"]).size().reset_index(name="Count")
    
    fig_service_tag = px.bar(
        service_tagging,
        x="Service",
        y="Count",
        color="Tagged",
        title="Resource Count by Service and Tagging Status",
        labels={"Count": "Number of Resources", "Tagged": "Tagging Status"},
        barmode="stack",
        color_discrete_map={"Yes": "#2ecc71", "No": "#e74c3c"}
    )
    fig_service_tag.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_service_tag, use_container_width=True)
    
    # Service summary table
    st.subheader("Service Summary Statistics")
    service_summary = df_filtered.groupby("Service").agg({
        "ResourceID": "count",
        "MonthlyCostUSD": ["sum", "mean"],
        "Tagged": lambda x: (x == "No").sum()
    })
    service_summary.columns = ["Total Resources", "Total Cost", "Avg Cost", "Untagged Count"]
    service_summary["Untagged %"] = (service_summary["Untagged Count"] / service_summary["Total Resources"] * 100).round(2)
    service_summary = service_summary.sort_values("Total Cost", ascending=False)
    service_summary["Total Cost"] = service_summary["Total Cost"].apply(lambda x: f"${x:,.2f}")
    service_summary["Avg Cost"] = service_summary["Avg Cost"].apply(lambda x: f"${x:,.2f}")
    
    st.dataframe(service_summary, use_container_width=True)

# TAB 4: BY ENVIRONMENT (Task 4.4)
with tab4:
    st.header("🌍 Environment Analysis")
    
    # Task 4.4: Cost by environment
    env_cost = df_filtered.groupby("Environment")["MonthlyCostUSD"].sum().sort_values(ascending=False).reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_env_bar = px.bar(
            env_cost,
            x="Environment",
            y="MonthlyCostUSD",
            title="Total Cost by Environment",
            labels={"MonthlyCostUSD": "Monthly Cost (USD)", "Environment": "Environment"},
            color="Environment",
            color_discrete_map={"Prod": "#e74c3c", "Dev": "#f39c12", "Test": "#3498db"},
            text_auto='.2s'
        )
        st.plotly_chart(fig_env_bar, use_container_width=True)
    
    with col2:
        fig_env_pie = px.pie(
            env_cost,
            names="Environment",
            values="MonthlyCostUSD",
            title="Cost Distribution by Environment",
            color="Environment",
            color_discrete_map={"Prod": "#e74c3c", "Dev": "#f39c12", "Test": "#3498db"},
            hole=0.4
        )
        st.plotly_chart(fig_env_pie, use_container_width=True)
    
    # Environment tagging analysis
    st.subheader("Environment Tagging Compliance")
    env_analysis = df_filtered.groupby(["Environment", "Tagged"]).agg({
        "ResourceID": "count",
        "MonthlyCostUSD": "sum"
    }).reset_index()
    env_analysis.columns = ["Environment", "Tagged", "ResourceCount", "TotalCost"]
    
    fig_env_tag = px.bar(
        env_analysis,
        x="Environment",
        y="ResourceCount",
        color="Tagged",
        title="Resource Count by Environment and Tagging Status",
        labels={"ResourceCount": "Number of Resources", "Tagged": "Tagging Status"},
        barmode="group",
        color_discrete_map={"Yes": "#2ecc71", "No": "#e74c3c"},
        text_auto=True
    )
    st.plotly_chart(fig_env_tag, use_container_width=True)
    
    # Environment summary
    st.subheader("Environment Summary Statistics")
    env_summary = df_filtered.groupby("Environment").agg({
        "ResourceID": "count",
        "MonthlyCostUSD": "sum",
        "Tagged": lambda x: (x == "No").sum()
    }).rename(columns={
        "ResourceID": "Total Resources",
        "MonthlyCostUSD": "Total Cost",
        "Tagged": "Untagged Count"
    })
    env_summary["Untagged %"] = (env_summary["Untagged Count"] / env_summary["Total Resources"] * 100).round(2)
    env_summary["Total Cost"] = env_summary["Total Cost"].apply(lambda x: f"${x:,.2f}")
    
    st.dataframe(env_summary, use_container_width=True)
    
    st.info("💡 **Insight:** Production environments typically have better tagging compliance, while Dev/Test environments often have more untagged resources.")

# TAB 5: REMEDIATION (Task Set 5)
with tab5:
    st.header("🔄 Tag Remediation Workflow")
    
    st.markdown("""
    This section allows you to simulate tag remediation by editing untagged resources.
    Fill in missing tag fields to improve compliance and cost visibility.
    """)
    
    # Get untagged resources
    untagged = df_filtered[df_filtered["Tagged"] == "No"].copy()
    
    if len(untagged) == 0:
        st.success("🎉 Excellent! All filtered resources are properly tagged!")
    else:
        st.warning(f"⚠️ Found {len(untagged)} untagged resources requiring attention (${untagged['MonthlyCostUSD'].sum():,.2f}/month)")
        
        # Task 5.1 & 5.2: Editable table for untagged resources
        st.subheader("Edit Untagged Resources")
        st.markdown("Fill in the missing tag fields below. Changes will be applied when you click 'Apply Remediation'.")
        
        # Select columns to display and edit
        editable_cols = ["ResourceID", "Service", "Region", "Department", "Project", 
                        "Environment", "Owner", "CostCenter", "MonthlyCostUSD"]
        
        # Create editable dataframe
        edited_df = st.data_editor(
            untagged[editable_cols],
            num_rows="fixed",
            use_container_width=True,
            key="untagged_editor",
            column_config={
                "ResourceID": st.column_config.TextColumn("Resource ID", disabled=True),
                "Service": st.column_config.TextColumn("Service", disabled=True),
                "Region": st.column_config.TextColumn("Region", disabled=True),
                "Department": st.column_config.TextColumn("Department", help="Fill in department"),
                "Project": st.column_config.TextColumn("Project", help="Fill in project name"),
                "Environment": st.column_config.SelectboxColumn(
                    "Environment",
                    options=["Prod", "Dev", "Test"],
                    help="Select environment"
                ),
                "Owner": st.column_config.TextColumn("Owner", help="Enter owner email"),
                "CostCenter": st.column_config.TextColumn("Cost Center", help="Enter cost center code"),
                "MonthlyCostUSD": st.column_config.NumberColumn(
                    "Monthly Cost",
                    format="$%.2f",
                    disabled=True
                )
            }
        )
        
        # Apply remediation button
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            if st.button("✅ Apply Remediation", type="primary", use_container_width=True):
                # Update the remediated dataframe
                df_remediated = df_original.copy()
                
                # Update edited rows
                for idx, row in edited_df.iterrows():
                    resource_id = row["ResourceID"]
                    mask = df_remediated["ResourceID"] == resource_id
                    
                    # Update fields
                    for col in ["Department", "Project", "Environment", "Owner", "CostCenter"]:
                        if pd.notna(row[col]) and row[col] != "":
                            df_remediated.loc[mask, col] = row[col]
                    
                    # Check if resource should now be tagged
                    tag_fields = ["Department", "Project", "Environment", "Owner", "CostCenter"]
                    filled_count = df_remediated.loc[mask, tag_fields].notna().sum(axis=1).values[0]
                    
                    # If at least 4 out of 5 key tags are filled, mark as tagged
                    if filled_count >= 4:
                        df_remediated.loc[mask, "Tagged"] = "Yes"
                
                # Recalculate completeness
                df_remediated = calculate_completeness(df_remediated)
                
                # Store in session state
                st.session_state.df_remediated = df_remediated
                st.session_state.remediation_applied = True
                
                st.success("✅ Remediation applied successfully!")
                st.rerun()
        
        with col2:
            if st.button("🔄 Reset Changes", use_container_width=True):
                st.session_state.df_remediated = df_original.copy()
                st.session_state.remediation_applied = False
                st.success("Reset to original data")
                st.rerun()
    
    # Task 5.3 & 5.4: Before vs After Metrics
    if st.session_state.remediation_applied:
        st.markdown("---")
        st.subheader("📊 Before vs After Comparison")
        
        # Calculate metrics for original
        orig_untagged_count = (df_original["Tagged"] == "No").sum()
        orig_total = len(df_original)
        orig_untagged_pct = (orig_untagged_count / orig_total * 100) if orig_total > 0 else 0
        orig_untagged_cost = df_original[df_original["Tagged"] == "No"]["MonthlyCostUSD"].sum()
        orig_total_cost = df_original["MonthlyCostUSD"].sum()
        orig_avg_completeness = df_original["TagCompletenessScore"].mean()
        
        # Calculate metrics for remediated
        df_rem = st.session_state.df_remediated
        rem_untagged_count = (df_rem["Tagged"] == "No").sum()
        rem_total = len(df_rem)
        rem_untagged_pct = (rem_untagged_count / rem_total * 100) if rem_total > 0 else 0
        rem_untagged_cost = df_rem[df_rem["Tagged"] == "No"]["MonthlyCostUSD"].sum()
        rem_total_cost = df_rem["MonthlyCostUSD"].sum()
        rem_avg_completeness = df_rem["TagCompletenessScore"].mean()
        
        # Display comparison
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📉 Before Remediation")
            st.metric("Untagged Resources", f"{orig_untagged_count}", f"{orig_untagged_pct:.1f}%")
            st.metric("Untagged Cost", f"${orig_untagged_cost:,.2f}")
            st.metric("Avg Completeness Score", f"{orig_avg_completeness:.2f}/6")
        
        with col2:
            st.markdown("### 📈 After Remediation")
            improvement_count = orig_untagged_count - rem_untagged_count
            improvement_cost = orig_untagged_cost - rem_untagged_cost
            improvement_completeness = rem_avg_completeness - orig_avg_completeness
            
            st.metric(
                "Untagged Resources",
                f"{rem_untagged_count}",
                f"-{improvement_count} ({rem_untagged_pct:.1f}%)",
                delta_color="inverse"
            )
            st.metric(
                "Untagged Cost",
                f"${rem_untagged_cost:,.2f}",
                f"-${improvement_cost:,.2f}",
                delta_color="inverse"
            )
            st.metric(
                "Avg Completeness Score",
                f"{rem_avg_completeness:.2f}/6",
                f"+{improvement_completeness:.2f}",
                delta_color="normal"
            )
        
        # Impact summary
        st.success(f"""
        **🎯 Remediation Impact:**
        - Tagged {improvement_count} additional resources
        - Improved cost visibility by ${improvement_cost:,.2f}/month
        - Increased average tag completeness by {improvement_completeness:.2f} points
        """)

# TAB 6: EXPORT DATA (Task 5.3)
with tab6:
    st.header("📥 Export Data")
    
    st.markdown("""
    Download the original and remediated datasets for further analysis or reporting.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Original Dataset")
        st.info(f"📊 {len(df_original)} resources")
        
        # Convert to CSV
        csv_original = df_original.to_csv(index=False)
        
        st.download_button(
            label="⬇️ Download Original CSV",
            data=csv_original,
            file_name="cloudmart_original.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col2:
        st.subheader("Remediated Dataset")
        if st.session_state.remediation_applied:
            st.success(f"✅ {len(st.session_state.df_remediated)} resources (remediated)")
            
            # Convert to CSV
            csv_remediated = st.session_state.df_remediated.to_csv(index=False)
            
            st.download_button(
                label="⬇️ Download Remediated CSV",
                data=csv_remediated,
                file_name="cloudmart_remediated.csv",
                mime="text/csv",
                use_container_width=True
            )
        else:
            st.warning("⚠️ No remediation applied yet. Apply remediation in the Remediation tab first.")
    
    st.markdown("---")
    
    # Export untagged resources
    st.subheader("Untagged Resources Export")
    untagged_export = df_original[df_original["Tagged"] == "No"]
    
    if len(untagged_export) > 0:
        st.info(f"📋 {len(untagged_export)} untagged resources (${untagged_export['MonthlyCostUSD'].sum():,.2f}/month)")
        
        csv_untagged = untagged_export.to_csv(index=False)
        
        st.download_button(
            label="⬇️ Download Untagged Resources CSV",
            data=csv_untagged,
            file_name="cloudmart_untagged.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.success("🎉 No untagged resources to export!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>CloudMart Resource Tagging Dashboard | Cloud Economics Lab - Week 10</p>
    <p>Built with Streamlit 🎈 | Data visualization powered by Plotly 📊</p>
</div>
""", unsafe_allow_html=True)
