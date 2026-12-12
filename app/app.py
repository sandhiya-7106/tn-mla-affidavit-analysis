"""Tamil Nadu MLA Affidavit Explorer.

Interactive companion to the analysis notebooks. Run from the project root with:
    streamlit run app/app.py
"""
import base64
from html import escape
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

# ---------- Paths and settings ----------
BASE = Path(__file__).resolve().parent.parent
PEOPLE_PATH = BASE / "data" / "processed" / "mla_people.csv"
CLUSTER_PATH = BASE / "data" / "processed" / "mla_clusters.csv"

SOURCE_TEXT = ("Self-sworn affidavits of the winning candidates, Tamil Nadu Assembly Election 2026 "
               "(Election Commission of India), as compiled by ADR / MyNeta.")
EDUCATION_ORDER = ["Up to 8th", "SSLC/HSLC/PUC", "Diploma/ITI", "Graduate", "Post Graduate", "Doctorate"]
AGE_ORDER = ["Under 40", "40-55", "Above 55"]
CASE_BAND_ORDER = ["0", "1", "2-5", "6-10", "11+"]
INK, MARIGOLD = "#4B2A8C", "#D98E04"
OPEN_STATUSES = ["Not checked", "Not found", "Mismatch"]

st.set_page_config(page_title="Tamil Nadu MLA Affidavit Explorer", page_icon="📊", layout="wide")


# ---------- Election theme ----------
# Repeating background: ballot box, "voted" stamp and inked finger
TILE = """<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260' viewBox='0 0 260 260'>
<g fill='none' stroke='#4B2A8C' stroke-opacity='.13' stroke-width='3' stroke-linejoin='round' stroke-linecap='round'>
<path d='M24 62h76v52H24zM18 62h88M48 62h28M52 62V30l30-6 5 38M59 42l6 6 11-14'/>
<circle cx='192' cy='70' r='30'/><circle cx='192' cy='70' r='23'/><path d='M180 70l9 9 17-19'/>
<path d='M112 226v-62a10 10 0 0 1 20 0v30c22 0 34 6 34 20v12M112 196l-14 10 14 24'/>
<path d='M115 168v-8a7 7 0 0 1 14 0v8z' fill='#4B2A8C' fill-opacity='.2'/>
</g></svg>"""
BALLOT_BOX = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 110'>
<path d='M38 58V12l44-6 6 52' fill='#fff'/><path d='M49 31l9 9 17-21' fill='none' stroke='#4B2A8C' stroke-width='6'/>
<path d='M10 58h100v10H10z' fill='#F2A900'/><path d='M18 68h84v38H18z' fill='#fff' fill-opacity='.9'/></svg>"""


def svg_uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Anek+Latin:wght@400;600;800&display=swap');
.stApp {{ background: #F5F2FC url("{svg_uri(TILE)}"); }}
header[data-testid="stHeader"] {{ background: transparent; }}
h1, h2, h3, .stApp p, .stApp label {{ font-family: 'Anek Latin', sans-serif; }}
.block-container {{ background: rgba(255,255,255,.93); padding: 4rem 2rem 2rem; }}
.hero {{ display: flex; align-items: center; justify-content: space-between; gap: 1rem; color: #fff;
        background: #32176B; border-bottom: 10px solid #F2A900; border-radius: 18px 18px 4px 4px;
        padding: 1.4rem 1.8rem; margin-bottom: 1rem; }}
.hero h1 {{ color: #fff; margin: 0; padding: 0; font-weight: 800; }}
.hero p {{ margin: .4rem 0 0; color: #E4DAFF; }}
.hero img {{ width: 120px; max-width: 22%; }}
[data-testid="stMetric"] {{ background: #fff; border: 2px dashed #7A5BC0; border-radius: 6px; padding: .8rem 1rem; }}
[data-testid="stSidebar"] {{ background: #24104F; border-right: 8px solid #F2A900; }}
[data-testid="stSidebar"] :is(h2, label p, [data-testid="stCaptionContainer"] p,
    [data-testid="stSliderThumbValue"], [data-testid="stSliderTickBar"] *) {{ color: #fff; }}
[data-testid="stSidebar"] button[kind="secondary"] {{ background: #F2A900; border: 0; width: 100%; }}
[data-testid="stSidebar"] button[kind="secondary"] p {{ color: #1D1233; font-weight: 600; }}
html {{ font-size: 18px; }}
button[data-baseweb="tab"] p, [data-testid="stTab"] p {{ font-size: 1.15rem; font-weight: 600; }}
[data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label p {{ font-size: 1.05rem; }}
[data-testid="stCaptionContainer"] p {{ font-size: .95rem; }}
</style>""", unsafe_allow_html=True)


# ---------- Data ----------
@st.cache_data
def load_data() -> pd.DataFrame:
    people = pd.read_csv(PEOPLE_PATH)
    if CLUSTER_PATH.exists():
        clusters = pd.read_csv(CLUSTER_PATH)[["Person_ID", "Cluster", "Cluster_Label"]]
        people = people.merge(clusters, on="Person_ID", how="left")
    else:
        people["Cluster"] = np.nan
    if "Cluster_Label" not in people.columns:
        people["Cluster_Label"] = np.nan
    people["Cluster_Label"] = people["Cluster_Label"].fillna("Not available")
    return people


def group_summary(data: pd.DataFrame, by: str) -> pd.DataFrame:
    """MLAs, median net worth, % with a declared case and mean cases for each group."""
    summary = data.groupby(by, observed=True).agg(
        MLAs=("Person_ID", "count"),
        Median_Net_Worth_Cr=("Net Worth Cr", "median"),
        Pct_With_Cases=("Has Criminal Case", lambda s: (s == "Yes").mean() * 100),
        Mean_Cases=("Criminal Cases", "mean"),
    ).reset_index()
    return summary.round(2)


def show_profile(person: pd.Series, everyone: pd.DataFrame) -> None:
    """Details and comparison graphs for one MLA."""
    with st.container(border=True):
        info_col = st.container()
        info_col.subheader(person["Candidate Name"])
        info_col.write(f"**{person['Party']}** | {person['Constituency']} constituency, {person['District']} district")
        a, b, c = info_col.columns(3)
        a.metric("Net worth", f"₹{person['Net Worth Cr']:,.2f} Cr")
        b.metric("Declared cases", f"{person['Criminal Cases']:.0f}")
        c.metric("Age", f"{person['Age']:.0f}")
        richer_than = (everyone["Net Worth Cr"] < person["Net Worth Cr"]).mean() * 100
        info_col.write(f"Education: {person['Education_Level']}  \nOccupation: {person['Occupation_Group']}  \n"
                       f"Profile: {person['Cluster_Label']}  \nNet worth is higher than {richer_than:.0f}% of MLAs.")
        if "Verified_Against_Affidavit" in person.index:
            info_col.caption(f"Affidavit check: {person['Verified_Against_Affidavit']}")

        party = everyone[everyone["Party"] == person["Party"]]
        groups = {"This MLA": None, f"{person['Party']} median": party, "All MLA median": everyone}
        rows = [{"Measure": label, "Who": who, "Value": person[col] if g is None else g[col].median()}
                for label, col in [("Assets", "Assets Cr"), ("Liabilities", "Liabilities Cr"),
                                   ("Net worth", "Net Worth Cr"), ("Declared cases", "Criminal Cases")]
                for who, g in groups.items()]
        compare = pd.DataFrame(rows)
        color = alt.Color("Who:N", sort=list(groups), title=None, legend=alt.Legend(orient="bottom"),
                          scale=alt.Scale(domain=list(groups), range=[INK, MARIGOLD, "#A8A0BC"]))
        money_col, case_col = st.columns([3, 1])
        for target, part, title in [(money_col, compare[compare["Measure"] != "Declared cases"], "₹ crore"),
                                    (case_col, compare[compare["Measure"] == "Declared cases"], "Cases")]:
            target.altair_chart(
                alt.Chart(part).mark_bar().encode(
                    x=alt.X("Measure:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
                    xOffset=alt.XOffset("Who:N", sort=list(groups)),
                    y=alt.Y("Value:Q", title=title), color=color,
                    tooltip=["Who", "Measure", alt.Tooltip("Value:Q", format=",.2f")]),
                width="stretch")


def asset_histogram(values_cr: pd.Series) -> pd.DataFrame:
    """Counts of MLAs by order of magnitude of declared assets (₹ crore)."""
    edges = 10.0 ** np.arange(-3, 5)
    counts, _ = np.histogram(values_cr, bins=edges)
    labels = [f"{lo:g} to {hi:g}" for lo, hi in zip(edges[:-1], edges[1:])]
    return pd.DataFrame({"Assets (₹ crore)": labels, "MLAs": counts})


try:
    data = load_data()
except FileNotFoundError:
    st.error(f"Data file not found: {PEOPLE_PATH.relative_to(BASE)}. "
             "Run the notebooks first (tn_mla_analysis.ipynb creates it).")
    st.stop()

# ---------- Sidebar filters ----------
age_min, age_max = int(data["Age"].min()), int(data["Age"].max())

st.session_state.setdefault("table_version", 0)


def reset_filters():
    """Runs before the rerun, so every widget is redrawn with its default."""
    for key in ["f_party", "f_district", "f_education", "f_cluster"]:
        st.session_state[key] = []
    st.session_state["f_age"] = (age_min, age_max)
    st.session_state["f_cases"] = "All"
    st.session_state["search"] = ""
    st.session_state["table_version"] += 1   # a new table key clears the selected MLA


st.sidebar.header("Filters")
st.sidebar.caption("Leave a list empty to include everything.")

party_order = data["Party"].value_counts().index.tolist()
selected_parties = st.sidebar.multiselect("Party", party_order, key="f_party", placeholder="All parties")
selected_districts = st.sidebar.multiselect("District", sorted(data["District"].unique()), key="f_district",
                                            placeholder="All districts")
selected_education = st.sidebar.multiselect("Education level", [e for e in EDUCATION_ORDER if e in set(data["Education_Level"])],
                                            key="f_education", placeholder="All levels")
cluster_labels = (data[["Cluster", "Cluster_Label"]].drop_duplicates().sort_values("Cluster")["Cluster_Label"].tolist())
selected_clusters = st.sidebar.multiselect("Profile (cluster)", cluster_labels, key="f_cluster", placeholder="All profiles")
age_range = st.sidebar.slider("Age", age_min, age_max, (age_min, age_max), key="f_age")
case_filter = st.sidebar.radio("Declared criminal cases", ["All", "With declared cases", "Without declared cases"], key="f_cases")

st.sidebar.button("Reset filters", on_click=reset_filters)

view = data.copy()
if selected_parties:
    view = view[view["Party"].isin(selected_parties)]
if selected_districts:
    view = view[view["District"].isin(selected_districts)]
if selected_education:
    view = view[view["Education_Level"].isin(selected_education)]
if selected_clusters:
    view = view[view["Cluster_Label"].isin(selected_clusters)]
view = view[view["Age"].between(*age_range)]
if case_filter == "With declared cases":
    view = view[view["Has Criminal Case"] == "Yes"]
elif case_filter == "Without declared cases":
    view = view[view["Has Criminal Case"] == "No"]

# ---------- Header ----------
election_year = data["Election Year"].iloc[0] if "Election Year" in data.columns else ""
st.markdown(f"""<div class="hero"><div><h1>Tamil Nadu MLA Affidavit Explorer</h1>
<p>Sitting MLAs, Assembly Election {election_year}: declared assets, liabilities and criminal cases</p></div>
<img src="{svg_uri(BALLOT_BOX)}" alt="Ballot box"></div>""", unsafe_allow_html=True)
st.info("A declared criminal case is **not** a conviction or proof of guilt. Figures are what each candidate declared in the "
        "affidavit and describe patterns in this dataset only.")

if view.empty:
    st.warning("No MLAs match the current filters. Widen the filters or press **Reset filters**.")
    st.stop()

# ---------- Key figures ----------
col1, col2, col3, col4 = st.columns(4)
col1.metric("MLAs shown", f"{len(view)} of {len(data)}")
col2.metric("Median net worth", f"₹{view['Net Worth Cr'].median():,.2f} Cr")
col3.metric("With a declared case", f"{(view['Has Criminal Case'] == 'Yes').mean() * 100:.1f}%")
col4.metric("Median age", f"{view['Age'].median():.0f}")

tab_overview, tab_compare, tab_profiles, tab_table, tab_about = st.tabs(
    ["Overview", "Compare groups", "Profiles", "MLA table", "About"])

# ---------- Overview ----------
with tab_overview:
    left, right = st.columns(2)
    with left:
        st.subheader("Declared assets")
        st.caption("Number of MLAs by size of declared assets (₹ crore, each step is ten times larger)")
        hist = asset_histogram(view["Assets Cr"])
        st.altair_chart(
            alt.Chart(hist).mark_bar(color=INK).encode(
                x=alt.X("Assets (₹ crore):N", sort=hist["Assets (₹ crore)"].tolist(), axis=alt.Axis(labelAngle=-30)),
                y=alt.Y("MLAs:Q"), tooltip=["Assets (₹ crore)", "MLAs"]),
            width="stretch")
    with right:
        st.subheader("Declared criminal cases")
        st.caption("Number of MLAs by number of declared cases")
        bands = view["Case Band"].astype(str).value_counts().reindex(CASE_BAND_ORDER, fill_value=0).rename_axis("Declared cases").reset_index(name="MLAs")
        st.altair_chart(
            alt.Chart(bands).mark_bar(color=MARIGOLD).encode(
                x=alt.X("Declared cases:N", sort=CASE_BAND_ORDER, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("MLAs:Q"), tooltip=["Declared cases", "MLAs"]),
            width="stretch")

# ---------- Compare groups ----------
with tab_compare:
    options = {"Party": ("Party", None), "District": ("District", None),
               "Education level": ("Education_Level", EDUCATION_ORDER),
               "Occupation group": ("Occupation_Group", None), "Age group": ("Age Group", AGE_ORDER)}
    control_left, control_right = st.columns([2, 1])
    choice = control_left.selectbox("Compare by", list(options), key="compare_by")
    min_group = control_right.slider("Minimum MLAs per group", 1, 30, 5, key="min_group",
                                     help="Small groups are hidden because their medians and percentages are unreliable.")
    column, order = options[choice]

    summary = group_summary(view, column)
    shown = summary[summary["MLAs"] >= min_group]
    hidden = len(summary) - len(shown)

    if shown.empty:
        st.info(f"No {choice.lower()} has at least {min_group} MLAs under the current filters.")
    else:
        sort_order = [o for o in order if o in set(shown[column])] if order else "-x"
        chart_left, chart_right = st.columns(2)
        for target, metric, title, colour in [(chart_left, "Median_Net_Worth_Cr", "Median net worth (₹ crore)", INK),
                                              (chart_right, "Pct_With_Cases", "% with a declared case", MARIGOLD)]:
            target.subheader(title)
            target.altair_chart(
                alt.Chart(shown).mark_bar(color=colour).encode(
                    y=alt.Y(f"{column}:N", sort=sort_order, title=None),
                    x=alt.X(f"{metric}:Q", title=title),
                    tooltip=[column, "MLAs", alt.Tooltip("Median_Net_Worth_Cr:Q", title="Median net worth (Cr)"),
                             alt.Tooltip("Pct_With_Cases:Q", title="% with cases")]),
                width="stretch")
        if hidden:
            st.caption(f"{hidden} group(s) with fewer than {min_group} MLAs are hidden from the charts and the table.")
        st.dataframe(
            shown.rename(columns={column: choice, "Median_Net_Worth_Cr": "Median net worth (₹ Cr)",
                                  "Pct_With_Cases": "% with a declared case", "Mean_Cases": "Mean declared cases"}),
            hide_index=True, width="stretch")

# ---------- Profiles (clusters) ----------
with tab_profiles:
    st.subheader("MLA profiles from K-Means clustering")
    st.write("MLAs were grouped by net worth, age and number of declared cases. Party, district and education were not used "
             "to form the groups. The groups are **descriptive segments of a continuous spread**, not natural categories; "
             "see the clustering notebook for the silhouette score and stability checks.")
    if (view["Cluster_Label"] == "Not available").all():
        st.info("Cluster information is not available. Run tn_mla_clustering.ipynb to create it.")
    else:
        profile = view.groupby("Cluster_Label").agg(
            MLAs=("Person_ID", "count"), Median_Age=("Age", "median"),
            Median_Net_Worth_Cr=("Net Worth Cr", "median"),
            Pct_With_Cases=("Has Criminal Case", lambda s: (s == "Yes").mean() * 100),
            Mean_Cases=("Criminal Cases", "mean")).round(2).reset_index().sort_values("Cluster_Label")
        st.dataframe(profile.rename(columns={"Cluster_Label": "Profile", "Median_Age": "Median age",
                                              "Median_Net_Worth_Cr": "Median net worth (₹ Cr)",
                                              "Pct_With_Cases": "% with a declared case",
                                              "Mean_Cases": "Mean declared cases"}),
                     hide_index=True, width="stretch")
        st.altair_chart(
            alt.Chart(view).mark_circle(opacity=0.65).encode(
                x=alt.X("Net Worth Cr:Q", scale=alt.Scale(type="symlog", constant=1), title="Net worth (₹ crore, symmetric-log scale)"),
                y=alt.Y("Age:Q", scale=alt.Scale(zero=False), title="Age"),
                size=alt.Size("Criminal Cases:Q", title="Declared cases", scale=alt.Scale(range=[30, 400])),
                color=alt.Color("Cluster_Label:N", title="Profile"),
                tooltip=["Candidate Name", "Party", "Constituency", "Age",
                         alt.Tooltip("Net Worth Cr:Q", title="Net worth (Cr)", format=",.2f"), "Criminal Cases", "Cluster_Label"]
            ).properties(height=420),
            width="stretch")

# ---------- MLA table ----------
with tab_table:
    search = st.text_input("Search by name or constituency", placeholder="Type part of a name", key="search")
    table = view
    if search.strip():
        text = search.strip().lower()
        table = view[view["Candidate Name"].str.lower().str.contains(text, regex=False)
                     | view["Constituency"].str.lower().str.contains(text, regex=False)]
    full = table
    columns = ["Candidate Name", "Party", "District", "Constituency", "Age", "Education_Level", "Occupation_Group",
               "Assets Cr", "Liabilities Cr", "Net Worth Cr", "Criminal Cases", "Cluster_Label"]
    columns = [c for c in columns if c in table.columns]
    table = table[columns].sort_values("Net Worth Cr", ascending=False)
    st.caption(f"{len(table)} MLAs. Amounts are in ₹ crore.")
    st.markdown("**Click a candidate's name** to see their details and graphs.")
    profile_slot = st.container()
    ids = full.loc[table.index, "Person_ID"].tolist()
    event = st.dataframe(
        table, hide_index=True, width="stretch",
        on_select="rerun", selection_mode=["single-row", "single-cell"],
        # key changes with the rows shown, so an old selection never points at another person
        key=f"mla_table_{st.session_state['table_version']}_{hash(tuple(ids))}",
        column_config={"Assets Cr": st.column_config.NumberColumn("Assets (₹ Cr)", format="%.2f"),
                       "Liabilities Cr": st.column_config.NumberColumn("Liabilities (₹ Cr)", format="%.2f"),
                       "Net Worth Cr": st.column_config.NumberColumn("Net worth (₹ Cr)", format="%.2f"),
                       "Criminal Cases": st.column_config.NumberColumn("Declared cases", format="%d")})
    picked = list(event.selection.rows) or [cell[0] for cell in event.selection.get("cells", [])]
    if picked:
        with profile_slot:
            show_profile(full.loc[table.index[picked[0]]], data)
    st.download_button("Download these rows as CSV", table.to_csv(index=False).encode("utf-8"),
                       file_name="mla_selection.csv", mime="text/csv")

# ---------- About ----------
with tab_about:
    st.subheader("About this app")
    st.markdown(f"""
**Source.** {SOURCE_TEXT}

**Unit of analysis.** One row per sitting MLA (a candidate who won two seats is counted once). Resigned MLAs are excluded.
Money values are in rupees crore (1 crore = 10,000,000).

**Method.** Data cleaning, exploratory analysis, statistical tests and K-Means clustering are in the notebooks of the project
repository. Medians are used because wealth is highly skewed.

**Limitations.**
- A declared case is not a conviction, and cases have no severity field.
- Small groups give unreliable percentages; use the minimum group size control.
- Differences between groups describe patterns and do not explain causes.
""")
    if {"Needs_Verification", "Verified_Against_Affidavit"} <= set(data.columns):
        flagged = data[data["Needs_Verification"]]
        open_flags = flagged[flagged["Verified_Against_Affidavit"].isin(OPEN_STATUSES)]
        st.markdown(f"**Data checks.** {len(flagged) - len(open_flags)} of {len(flagged)} unusual values (very large assets, "
                    "liabilities above assets) are confirmed against the original affidavit.")
