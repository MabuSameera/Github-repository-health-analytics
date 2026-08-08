import streamlit as st
import pandas as pd
st.set_page_config(
    page_title="GitHub Repository Health Analytics",
    page_icon="📊",
    layout="wide"
)
st.markdown(
    """
    <style>

    .main-title {
        font-size: 40px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 17px;
        color: #9ca3af;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 26px;
        font-weight: 650;
        margin-top: 10px;
        margin-bottom: 15px;
    }

    [data-testid="stMetricValue"] {
        font-size: 30px;
        font-weight: 700;
    }

    </style>
    """,
    unsafe_allow_html=True
)
@st.cache_data
def load_data():

    data = pd.read_csv(
        "data/processed/repository_health_dashboard.csv"
    )
    numeric_columns = [
        "health_score",
        "stars",
        "forks",
        "contributor_count",
        "commits_per_day",
        "days_since_last_commit"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )

    return data


df = load_data()
st.markdown(
    '<div class="main-title">📊 GitHub Repository Health Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Analyze repository activity, community engagement, '
    'maintenance and overall repository health.'
    '</div>',
    unsafe_allow_html=True
)


st.divider()
st.sidebar.header("🔎 Dashboard Filters")

st.sidebar.markdown(
    "Use the filters below to explore repositories."
)

health_options = [
    "Healthy",
    "At Risk",
    "Abandoned"
]

health_filter = st.sidebar.multiselect(
    "Health Status",
    options=health_options,
    default=health_options
)

max_stars = int(
    df["stars"].max()
)

min_stars = st.sidebar.number_input(
    "Minimum Stars",
    min_value=0,
    max_value=max_stars,
    value=0,
    step=100
)

search_repo = st.sidebar.text_input(
    "Search Repository",
    placeholder="e.g. microsoft/vscode"
)


filtered_df = df.copy()


if health_filter:

    filtered_df = filtered_df[
        filtered_df["health_status"].isin(
            health_filter
        )
    ]


filtered_df = filtered_df[
    filtered_df["stars"] >= min_stars
]

if search_repo:

    filtered_df = filtered_df[
        filtered_df["full_name"].str.contains(
            search_repo,
            case=False,
            na=False
        )
    ]


if filtered_df.empty:

    st.warning(
        "⚠️ No repositories match the selected filters."
    )

    st.stop()


total_repos = len(filtered_df)


healthy = (
    filtered_df["health_status"] == "Healthy"
).sum()


at_risk = (
    filtered_df["health_status"] == "At Risk"
).sum()


abandoned = (
    filtered_df["health_status"] == "Abandoned"
).sum()


avg_health = filtered_df[
    "health_score"
].mean()


avg_stars = filtered_df[
    "stars"
].mean()


col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    st.metric(
        "Total Repositories",
        f"{total_repos:,}"
    )


with col2:

    st.metric(
        "🟢 Healthy",
        f"{healthy:,}"
    )


with col3:

    st.metric(
        "🟠 At Risk",
        f"{at_risk:,}"
    )


with col4:

    st.metric(
        "🔴 Abandoned",
        f"{abandoned:,}"
    )


with col5:

    st.metric(
        "Avg Health Score",
        f"{avg_health:.1f}"
    )


st.divider()


st.markdown(
    '<div class="section-title">'
    '📊 Repository Health Distribution'
    '</div>',
    unsafe_allow_html=True
)


health_counts = (
    filtered_df["health_status"]
    .value_counts()
    .reindex(
        [
            "Healthy",
            "At Risk",
            "Abandoned"
        ],
        fill_value=0
    )
)


col1, col2 = st.columns(2)


with col1:

    st.bar_chart(
        health_counts
    )


with col2:

    health_table = (
        health_counts
        .reset_index()
    )

    health_table.columns = [
        "Health Status",
        "Repositories"
    ]

    st.dataframe(
        health_table,
        use_container_width=True,
        hide_index=True
    )


st.divider()

st.subheader(
    "📌 Repository Health Percentage"
)


health_percentage = (
    health_counts / total_repos * 100
).round(1)


col1, col2, col3 = st.columns(3)


with col1:

    st.metric(
        "🟢 Healthy %",
        f"{health_percentage['Healthy']:.1f}%"
    )


with col2:

    st.metric(
        "🟠 At Risk %",
        f"{health_percentage['At Risk']:.1f}%"
    )


with col3:

    st.metric(
        "🔴 Abandoned %",
        f"{health_percentage['Abandoned']:.1f}%"
    )


st.divider()

st.subheader(
    "🏆 Top 10 Repositories by Health Score"
)


top_10 = (
    filtered_df[
        [
            "full_name",
            "health_score",
            "health_status",
            "stars",
            "forks"
        ]
    ]
    .sort_values(
        "health_score",
        ascending=False
    )
    .head(10)
)


top_10 = top_10.reset_index(
    drop=True
)

top_10.index = top_10.index + 1


st.dataframe(
    top_10,
    use_container_width=True
)


st.divider()

st.subheader(
    "💡 Executive Insights"
)


healthy_percentage = (
    healthy / total_repos * 100
)


at_risk_percentage = (
    at_risk / total_repos * 100
)


abandoned_percentage = (
    abandoned / total_repos * 100
)


insight_col1, insight_col2 = st.columns(2)
with insight_col1:

    st.markdown(
        "### 📊 Portfolio Overview"
    )

    st.info(
        f"🟢 **{healthy_percentage:.1f}%** "
        "of repositories are classified as Healthy."
    )

    st.warning(
        f"🟠 **{at_risk_percentage:.1f}%** "
        "of repositories are currently At Risk."
    )

    st.error(
        f"🔴 **{abandoned_percentage:.1f}%** "
        "of repositories are classified as Abandoned."
    )
with insight_col2:

    st.markdown(
        "### 🎯 Management Focus"
    )

    if at_risk > healthy:

        st.write(
            "⚠️ At Risk repositories outnumber "
            "Healthy repositories. Maintenance and "
            "developer activity should be prioritized."
        )

    else:

        st.write(
            "✅ Healthy repositories currently "
            "outnumber At Risk repositories."
        )


    if abandoned > 0:

        st.write(
            f"🔴 **{abandoned} repositories** "
            "require a maintenance review because "
            "of low recent activity."
        )


    st.write(
        f"📈 Average repository health score: "
        f"**{avg_health:.1f}/100**"
    )


    st.write(
        f"⭐ Average repository stars: "
        f"**{avg_stars:,.0f}**"
    )


st.divider()

st.subheader(
    "🚨 Repositories Requiring Attention"
)


attention_df = (
    filtered_df[
        [
            "full_name",
            "health_score",
            "health_status",
            "days_since_last_commit",
            "contributor_count",
            "commits_per_day"
        ]
    ]
    .sort_values(
        "health_score",
        ascending=True
    )
    .head(10)
)


attention_df = attention_df.reset_index(
    drop=True
)

attention_df.index = attention_df.index + 1


st.dataframe(
    attention_df,
    use_container_width=True
)


st.divider()

st.subheader(
    "📈 Repository Activity"
)


col1, col2 = st.columns(2)

with col1:

    st.markdown(
        "**⭐ Stars vs Health Score**"
    )

    stars_chart = filtered_df[
        [
            "stars",
            "health_score"
        ]
    ].copy()

    stars_chart = stars_chart.set_index(
        "stars"
    )

    st.scatter_chart(
        stars_chart,
        y="health_score"
    )

with col2:

    st.markdown(
        "**👥 Contributors vs Health Score**"
    )

    contributor_chart = filtered_df[
        [
            "contributor_count",
            "health_score"
        ]
    ].copy()

    contributor_chart = contributor_chart.set_index(
        "contributor_count"
    )

    st.scatter_chart(
        contributor_chart,
        y="health_score"
    )


st.divider()

st.subheader(
    "💻 Repository Commit Activity"
)


commit_chart = (
    filtered_df[
        [
            "full_name",
            "commits_per_day"
        ]
    ]
    .sort_values(
        "commits_per_day",
        ascending=False
    )
    .head(10)
)


commit_chart = commit_chart.set_index(
    "full_name"
)


st.bar_chart(
    commit_chart[
        "commits_per_day"
    ]
)


st.divider()

st.subheader(
    "💻 Repository Languages"
)


language_counts = (
    filtered_df["language"]
    .fillna("Unknown")
    .value_counts()
    .head(10)
)


st.bar_chart(
    language_counts
)


st.divider()

st.subheader(
    "🔎 Repository Explorer"
)


explorer_columns = [
    "full_name",
    "health_score",
    "health_status",
    "stars",
    "forks",
    "contributor_count",
    "commits_per_day",
    "days_since_last_commit"
]


available_columns = [
    column
    for column in explorer_columns
    if column in filtered_df.columns
]


explorer_df = (
    filtered_df[
        available_columns
    ]
    .sort_values(
        "health_score",
        ascending=False
    )
)


st.dataframe(
    explorer_df,
    use_container_width=True,
    hide_index=True
)


st.divider()

st.subheader(
    "💡 Key Insights"
)


st.markdown(
    f"""
    - 🟢 **{healthy_percentage:.1f}%** of repositories are classified as **Healthy**.
    - 🟠 **{at_risk_percentage:.1f}%** of repositories are currently **At Risk**.
    - 🔴 **{abandoned_percentage:.1f}%** of repositories are classified as **Abandoned**.
    - 📈 Average repository health score is **{avg_health:.1f}/100**.
    - ⭐ Average repository stars are **{avg_stars:,.0f}**.
    - 📦 Total repositories analyzed: **{total_repos:,}**.
    """
)


st.divider()

st.caption(
    "GitHub Repository Health Analytics | "
    "Python • Pandas • GitHub REST API • Streamlit"
)