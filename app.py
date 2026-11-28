import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="SHARP-M | Research Intelligence",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).parent / "data" / "SHARP_M_Verified_Literature_Dataset.csv"

NUMERIC_COLUMNS = [
    "Year", "Filler_Loading", "Healing_Temperature_C", "Healing_Time_Hours",
    "Healing_Efficiency_Percent", "Tensile_Recovery_Percent",
    "Electrical_Recovery_Percent", "Conductivity_Original",
    "Conductivity_Healed", "Healing_Cycles"
]

@st.cache_data
def load_data(uploaded_file=None):
    if uploaded_file is not None:
        data = pd.read_csv(uploaded_file)
    elif DATA_PATH.exists():
        data = pd.read_csv(DATA_PATH)
    else:
        return pd.DataFrame()
    for col in NUMERIC_COLUMNS:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")
    return data

def has_col(data, col):
    return col in data.columns

def safe_unique(data, col):
    if not has_col(data, col):
        return []
    vals = data[col].dropna().astype(str).unique().tolist()
    return sorted(vals)

def metric_value(data, col, suffix=""):
    if has_col(data, col):
        s = pd.to_numeric(data[col], errors="coerce").dropna()
        if not s.empty:
            return f"{s.median():.2f}{suffix}"
    return "Not reported"

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2.5rem;}
.hero {
  padding: 1.5rem 1.7rem; border-radius: 16px;
  background: linear-gradient(115deg,#10243a,#1c5263);
  color: white; margin-bottom: 1rem;
}
.hero h1 {margin:0; font-size:2.3rem;}
.hero p {margin:.45rem 0 0 0; opacity:.92;}
.small-note {color: #6b7280; font-size:.88rem;}
</style>
<div class="hero">
  <h1>🪐 SHARP-M</h1>
  <p><b>Self-Healing and Adaptive Research for Planetary Materials</b></p>
  <p>Materials that recover. Research that reaches beyond Earth.</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "Literature-based research workspace | Early-stage investigation | "
    "Not a validated material-selection or Mars-compatibility prediction system"
)

with st.sidebar:
    st.header("Research workspace")
    page = st.radio(
        "Navigate",
        [
            "Overview",
            "Literature Explorer",
            "Material Comparison",
            "Planetary Evidence Screen",
            "Recovery Analysis",
            "Research Gap Detector",
            "Record & Export",
        ],
    )
    st.divider()
    st.subheader("Data source")
    uploaded = st.file_uploader("Optional: upload an updated CSV", type=["csv"])
    st.caption("If no file is uploaded, the bundled dataset is used.")

df = load_data(uploaded)

if df.empty:
    st.error("No dataset found. Upload a CSV with SHARP-M literature records.")
    st.stop()

required_display = ["Paper_ID", "Article_Title", "Polymer_Matrix", "DOI"]
for c in required_display:
    if c not in df.columns:
        st.warning(f"Expected column not found: {c}. Some modules may be limited.")

if page == "Overview":
    st.subheader("Research Command Center")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Dataset records", len(df))
    c2.metric("Unique papers", df["DOI"].nunique() if "DOI" in df.columns else "—")
    c3.metric("Polymer systems", df["Polymer_Matrix"].nunique() if "Polymer_Matrix" in df.columns else "—")
    c4.metric("Conductive filler types", df["Conductive_Filler"].nunique() if "Conductive_Filler" in df.columns else "—")

    st.markdown("### Research scope")
    st.write(
        "SHARP-M investigates intrinsically self-healing conductive polymer "
        "nanocomposites and the evidence relevant to flexible protective materials "
        "for extreme planetary environments."
    )
    st.info(
        "Scientific boundary: the current database is preliminary and includes "
        "abstract-/figure-caption-level extractions. A reported property under one "
        "condition does not establish Mars compatibility."
    )
    if "Evidence_Level" in df.columns:
        st.markdown("### Evidence-level distribution")
        counts = df["Evidence_Level"].fillna("Not specified").value_counts().rename_axis("Evidence level").reset_index(name="Records")
        st.plotly_chart(px.bar(counts, x="Evidence level", y="Records"), use_container_width=True)
    st.markdown("### Recent records")
    show_cols = [c for c in ["Paper_ID","Year","Article_Title","Polymer_Matrix","Conductive_Filler","Evidence_Level"] if c in df.columns]
    st.dataframe(df[show_cols], use_container_width=True, hide_index=True)

elif page == "Literature Explorer":
    st.subheader("Literature Explorer")
    filtered = df.copy()
    cols = st.columns(3)
    filter_specs = [
        ("Polymer_Matrix", "Polymer matrix", cols[0]),
        ("Conductive_Filler", "Conductive filler", cols[1]),
        ("Healing_Mechanism", "Healing mechanism", cols[2]),
    ]
    for col, label, slot in filter_specs:
        if col in filtered.columns:
            options = safe_unique(filtered, col)
            chosen = slot.multiselect(label, options, default=[])
            if chosen:
                filtered = filtered[filtered[col].astype(str).isin(chosen)]
    if "Year" in filtered.columns:
        years = pd.to_numeric(filtered["Year"], errors="coerce").dropna()
        if not years.empty:
            lo, hi = int(years.min()), int(years.max())
            yr = st.slider("Publication year range", lo, hi, (lo, hi))
            filtered = filtered[filtered["Year"].between(yr[0], yr[1])]
    st.write(f"Showing **{len(filtered)}** of **{len(df)}** records.")
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    if "Article_Title" in filtered.columns:
        st.markdown("### Source details")
        titles = filtered["Article_Title"].fillna("Untitled").astype(str).tolist()
        if titles:
            selected_title = st.selectbox("Select a paper record", titles)
            row = filtered[filtered["Article_Title"].astype(str) == selected_title].iloc[0]
            st.write("**Authors:**", row.get("Authors", "Not recorded"))
            st.write("**Journal:**", row.get("Journal", "Not recorded"))
            st.write("**Evidence level:**", row.get("Evidence_Level", "Not recorded"))
            st.write("**Source location:**", row.get("Source_Location", "Not recorded"))
            st.write("**Limitations:**", row.get("Limitations", "Not recorded"))
            url = row.get("Source_URL", "")
            doi = row.get("DOI", "")
            if pd.notna(url) and str(url).startswith("http"):
                st.link_button("Open publisher/source page", str(url))
            elif pd.notna(doi):
                st.write("DOI:", doi)

elif page == "Material Comparison":
    st.subheader("Material Comparison Workspace")
    st.caption("Compare literature records; this is descriptive, not a validated ranking.")
    if "Paper_ID" in df.columns:
        labels = []
        for _, r in df.iterrows():
            title = str(r.get("Article_Title", r["Paper_ID"]))
            labels.append(f'{r["Paper_ID"]} — {title[:75]}')
        chosen = st.multiselect("Choose up to 4 records", labels, default=labels[:min(2,len(labels))], max_selections=4)
        selected = df.iloc[[labels.index(x) for x in chosen]] if chosen else df.iloc[0:0]
        if not selected.empty:
            display_cols = [c for c in [
                "Paper_ID","Year","Polymer_Matrix","Conductive_Filler","Healing_Mechanism",
                "Healing_Temperature_C","Healing_Time_Hours","Healing_Efficiency_Percent",
                "Tensile_Recovery_Percent","Electrical_Recovery_Percent",
                "External_Stimulus","Low_Temperature_Test","Evidence_Level","Limitations"
            ] if c in selected.columns]
            st.dataframe(selected[display_cols], use_container_width=True, hide_index=True)
            st.warning("Do not compare percentages unless their definitions, test protocols and conditions are compatible.")
        else:
            st.info("Select one or more records to compare.")

elif page == "Planetary Evidence Screen":
    st.subheader("Planetary Environment Evidence Screen")
    st.write("This screen checks what has been reported. It does not calculate Mars suitability.")
    conditions = {
        "Low-temperature testing": "Low_Temperature_Test",
        "Reported healing temperature": "Healing_Temperature_C",
        "Dry / water-free condition": "Experimental_Conditions",
        "Reduced-pressure testing": "Experimental_Conditions",
        "Dust / abrasion testing": "Experimental_Conditions",
        "External healing stimulus": "External_Stimulus",
    }
    criterion = st.selectbox("Choose evidence dimension", list(conditions))
    col = conditions[criterion]
    if col in df.columns:
        view_cols = [c for c in ["Paper_ID","Article_Title","Polymer_Matrix","Conductive_Filler",col,"Evidence_Level","Limitations"] if c in df.columns]
        st.dataframe(df[view_cols], use_container_width=True, hide_index=True)
        st.info(
            "A condition is only considered demonstrated when the source explicitly reports a corresponding experiment. "
            "Text-searching an abstract or limitation field is not equivalent to a verified test."
        )
    else:
        st.warning(f"The dataset does not contain the field {col}.")

elif page == "Recovery Analysis":
    st.subheader("Mechanical & Electrical Recovery")
    st.caption("Mechanical recovery and electrical recovery are separate outcomes.")
    xcol = "Tensile_Recovery_Percent"
    ycol = "Electrical_Recovery_Percent"
    if xcol in df.columns and ycol in df.columns:
        plot_df = df.copy()
        plot_df[xcol] = pd.to_numeric(plot_df[xcol], errors="coerce")
        plot_df[ycol] = pd.to_numeric(plot_df[ycol], errors="coerce")
        valid = plot_df.dropna(subset=[xcol,ycol])
        st.metric("Records with both recovery measurements", len(valid))
        if not valid.empty:
            fig = px.scatter(
                valid, x=xcol, y=ycol, color="Polymer_Matrix" if "Polymer_Matrix" in valid else None,
                hover_data=[c for c in ["Paper_ID","Article_Title","DOI"] if c in valid],
                labels={xcol:"Tensile recovery (%)", ycol:"Electrical recovery (%)"},
                title="Mechanical versus electrical recovery"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No records currently contain both numeric recovery values. The chart is intentionally not fabricated.")
        st.dataframe(df[[c for c in ["Paper_ID","Tensile_Recovery_Percent","Electrical_Recovery_Percent","Limitations"] if c in df.columns]], use_container_width=True, hide_index=True)
    else:
        st.warning("Required recovery columns are not available.")

elif page == "Research Gap Detector":
    st.subheader("Research Gap Detector")
    st.write("Identifies missing values in the current database; these are database gaps, not proof that the wider literature lacks the research.")
    gap_fields = [
        "Healing_Temperature_C","Healing_Time_Hours","Healing_Efficiency_Percent",
        "Tensile_Recovery_Percent","Electrical_Recovery_Percent",
        "Conductivity_Original","Conductivity_Healed","Healing_Cycles",
        "Filler_Loading","Low_Temperature_Test"
    ]
    gap_fields = [c for c in gap_fields if c in df.columns]
    gap = pd.DataFrame({
        "Parameter": gap_fields,
        "Missing records": [int(df[c].isna().sum()) for c in gap_fields],
        "Available records": [int(df[c].notna().sum()) for c in gap_fields],
    })
    st.dataframe(gap, use_container_width=True, hide_index=True)
    if not gap.empty:
        st.plotly_chart(px.bar(gap, x="Parameter", y="Missing records", title="Missing evidence fields in current dataset"), use_container_width=True)
    st.warning("Before interpreting a missing field as a research gap, inspect the full paper and supplementary information.")

elif page == "Record & Export":
    st.subheader("Database Manager")
    st.write("Download the current working dataset. Uploading a file in the sidebar does not overwrite the bundled source.")
    st.dataframe(df, use_container_width=True, hide_index=True)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered/current database as CSV",
        data=csv,
        file_name="SHARP_M_Literature_Database.csv",
        mime="text/csv",
    )
    st.caption("Keep a dated backup before replacing any curated research data.")
