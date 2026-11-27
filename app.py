import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="University Student Performance Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data():
    df = pd.read_csv("data.csv", sep=";")
    # Clean hidden tabs/spaces in column names
    df.columns = df.columns.str.strip()
    return df

df = load_data()

# Handle missing/NaN values in Target column safely
df["Target_Label"] = (
    df["Target"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
    .replace({"": "Unknown", "nan": "Unknown", "None": "Unknown"})
)

df["Gender_Label"] = df["Gender"].map({0: "Female", 1: "Male"}).fillna("Unknown")
df["Scholarship_Label"] = df["Scholarship holder"].map({0: "No", 1: "Yes"}).fillna("Unknown")
df["Debtor_Label"] = df["Debtor"].map({0: "No", 1: "Yes"}).fillna("Unknown")
df["Tuition_Label"] = df["Tuition fees up to date"].map({0: "No", 1: "Yes"}).fillna("Unknown")
df["Daytime_Label"] = df["Daytime/evening attendance"].map({0: "Evening", 1: "Daytime"}).fillna("Unknown")
df["Displaced_Label"] = df["Displaced"].map({0: "No", 1: "Yes"}).fillna("Unknown")
df["Special_Needs_Label"] = df["Educational special needs"].map({0: "No", 1: "Yes"}).fillna("Unknown")

course_map = {
    33: "Technology in Hospitality and Tourism",
    171: "Biofuel Production Technologies",
    8014: "Basic Education",
    9003: "Agronomy",
    9070: "Social Service (evening)",
    9085: "Agronomy (evening)",
    9119: "Communication Design",
    9130: "Veterinary Nursing",
    9147: "Informatics Engineering",
    9238: "Equine Science",
    9254: "Management",
    9500: "Social Service",
    9556: "Tourism",
    9670: "Nursing",
    9773: "Oral Hygiene",
    9853: "Advertising and Marketing Management",
    9991: "Journalism and Communication"
}
df["Course_Label"] = df["Course"].map(course_map).fillna("Other Course")

nationality_map = {
    1: "Portuguese", 2: "German", 6: "Spanish", 11: "Italian", 13: "Dutch",
    14: "English", 17: "Lithuanian", 18: "Angolan", 19: "Cape Verdean",
    21: "Guinean", 22: "Mozambican", 24: "Santomean", 25: "Turkish",
    26: "Brazilian", 32: "Romanian", 39: "Moldovan", 41: "Mexican",
    42: "Ukrainian", 44: "Russian", 45: "Cuban", 51: "Colombian", 62: "Other"
}
df["Nationality_Label"] = df["Nacionality"].map(nationality_map).fillna("Other")

marital_map = {
    1: "Single", 2: "Married", 3: "Divorced",
    4: "Widowed", 5: "Legally Separated", 6: "Facto Union"
}
df["Marital_Label"] = df["Marital status"].map(marital_map).fillna("Other")

COLOR_MAP = {
    "Graduate": "#2E8B57",
    "Dropout": "#DC143C",
    "Enrolled": "#FFD700",
    "Unknown": "#636EFA"
}

st.title("🎓 University Student Performance Analysis Dashboard")

if set(df["Target_Label"].unique()) == {"Unknown"}:
    st.info("ℹ️ Note: The 'Target' outcome column in data.csv has no labels, so records are grouped under 'Unknown'.")

# Sidebar Filters
st.sidebar.header("🔍 Filters")

target_options = sorted(df["Target_Label"].unique())
target_filter = st.sidebar.multiselect("Target Status", options=target_options, default=target_options)

gender_options = sorted(df["Gender_Label"].unique())
gender_filter = st.sidebar.multiselect("Gender", options=gender_options, default=gender_options)

course_options = sorted(df["Course_Label"].unique())
course_filter = st.sidebar.multiselect("Course", options=course_options, default=course_options)

scholarship_options = sorted(df["Scholarship_Label"].unique())
scholarship_filter = st.sidebar.multiselect("Scholarship Holder", options=scholarship_options, default=scholarship_options)

debtor_options = sorted(df["Debtor_Label"].unique())
debtor_filter = st.sidebar.multiselect("Debtor", options=debtor_options, default=debtor_options)

daytime_options = sorted(df["Daytime_Label"].unique())
daytime_filter = st.sidebar.multiselect("Attendance", options=daytime_options, default=daytime_options)

min_age = int(df["Age at enrollment"].min())
max_age = int(df["Age at enrollment"].max())
age_range = st.sidebar.slider("Age at Enrollment", min_value=min_age, max_value=max_age, value=(min_age, max_age))

filtered_df = df[
    (df["Target_Label"].isin(target_filter)) &
    (df["Gender_Label"].isin(gender_filter)) &
    (df["Course_Label"].isin(course_filter)) &
    (df["Scholarship_Label"].isin(scholarship_filter)) &
    (df["Debtor_Label"].isin(debtor_filter)) &
    (df["Daytime_Label"].isin(daytime_filter)) &
    (df["Age at enrollment"].between(age_range[0], age_range[1]))
]

if filtered_df.empty:
    st.warning("⚠️ No student records match your current filter selection. Please adjust the sidebar filters.")
    st.stop()

# KPI Metrics
total_students = len(filtered_df)
graduates = int((filtered_df["Target_Label"] == "Graduate").sum())
dropouts = int((filtered_df["Target_Label"] == "Dropout").sum())
enrolled = int((filtered_df["Target_Label"] == "Enrolled").sum())
avg_admission_grade = filtered_df["Admission grade"].mean()
avg_age = filtered_df["Age at enrollment"].mean()

col1, col2, col3, col4, col5, col6 = st.columns(6)
col1.metric("📊 Total Students", f"{total_students:,}")
col2.metric("🎓 Graduates", f"{graduates:,}", f"{graduates / total_students * 100:.1f}%")
col3.metric("❌ Dropouts", f"{dropouts:,}", f"{dropouts / total_students * 100:.1f}%")
col4.metric("📚 Enrolled", f"{enrolled:,}", f"{enrolled / total_students * 100:.1f}%")
col5.metric("📝 Avg Admission Grade", f"{avg_admission_grade:.1f}")
col6.metric("🎂 Avg Age", f"{avg_age:.1f}")

st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Overview", "🎯 Performance", "👥 Demographics", "📚 Academic", "💰 Financial"
])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        target_counts = filtered_df["Target_Label"].value_counts().reset_index()
        target_counts.columns = ["Target", "Count"]
        fig = px.pie(
            target_counts, values="Count", names="Target",
            title="Student Status Distribution",
            color="Target", color_discrete_map=COLOR_MAP, hole=0.4
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.histogram(
            filtered_df, x="Age at enrollment", color="Target_Label",
            title="Age Distribution by Status", nbins=20,
            color_discrete_map=COLOR_MAP, barmode="overlay", opacity=0.7
        )
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        course_status = filtered_df.groupby(["Course_Label", "Target_Label"]).size().reset_index(name="Count")
        fig = px.bar(
            course_status, x="Course_Label", y="Count", color="Target_Label",
            title="Student Status by Course", color_discrete_map=COLOR_MAP
        )
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        gender_status = filtered_df.groupby(["Gender_Label", "Target_Label"]).size().reset_index(name="Count")
        fig = px.bar(
            gender_status, x="Gender_Label", y="Count", color="Target_Label",
            title="Student Status by Gender", color_discrete_map=COLOR_MAP, barmode="group"
        )
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(
            filtered_df, x="Target_Label", y="Admission grade", color="Target_Label",
            title="Admission Grade by Student Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.box(
            filtered_df, x="Target_Label", y="Curricular units 1st sem (grade)", color="Target_Label",
            title="1st Semester Grade by Student Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig = px.box(
            filtered_df, x="Target_Label", y="Curricular units 2nd sem (grade)", color="Target_Label",
            title="2nd Semester Grade by Student Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = px.scatter(
            filtered_df, x="Curricular units 1st sem (grade)", y="Curricular units 2nd sem (grade)",
            color="Target_Label", title="1st vs 2nd Semester Grades",
            color_discrete_map=COLOR_MAP, opacity=0.6
        )
        st.plotly_chart(fig, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        fig = px.violin(
            filtered_df, x="Target_Label", y="Curricular units 1st sem (approved)", color="Target_Label",
            title="1st Semester Units Approved by Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    with c6:
        fig = px.violin(
            filtered_df, x="Target_Label", y="Curricular units 2nd sem (approved)", color="Target_Label",
            title="2nd Semester Units Approved by Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    c1, c2 = st.columns(2)
    with c1:
        nationality_counts = filtered_df["Nationality_Label"].value_counts().head(15).reset_index()
        nationality_counts.columns = ["Nationality", "Count"]
        fig = px.bar(
            nationality_counts, x="Nationality", y="Count", title="Top 15 Nationalities",
            color="Count", color_continuous_scale="Viridis"
        )
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        marital_counts = filtered_df["Marital_Label"].value_counts().reset_index()
        marital_counts.columns = ["Status", "Count"]
        fig = px.pie(marital_counts, values="Count", names="Status", title="Marital Status Distribution", hole=0.4)
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig = px.histogram(
            filtered_df, x="Age at enrollment", color="Gender_Label",
            title="Age Distribution by Gender", nbins=20, barmode="overlay", opacity=0.7
        )
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        sunburst_df = (
            filtered_df.groupby(["Daytime_Label", "Gender_Label", "Target_Label"])
            .size()
            .reset_index(name="Count")
        )
        fig = px.sunburst(
            sunburst_df, path=["Daytime_Label", "Gender_Label", "Target_Label"],
            values="Count", title="Attendance → Gender → Status"
        )
        st.plotly_chart(fig, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        displaced_counts = filtered_df["Displaced_Label"].value_counts().reset_index()
        displaced_counts.columns = ["Displaced", "Count"]
        fig = px.pie(displaced_counts, values="Count", names="Displaced", title="Displaced Students", hole=0.4)
        st.plotly_chart(fig, use_container_width=True)

    with c6:
        special_needs = filtered_df["Special_Needs_Label"].value_counts().reset_index()
        special_needs.columns = ["Needs", "Count"]
        fig = px.pie(special_needs, values="Count", names="Needs", title="Educational Special Needs", hole=0.4)
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    c1, c2 = st.columns(2)
    with c1:
        fig = px.scatter(
            filtered_df, x="Curricular units 1st sem (enrolled)", y="Curricular units 1st sem (approved)",
            color="Target_Label", size="Curricular units 1st sem (grade)",
            title="1st Semester: Enrolled vs Approved Units",
            color_discrete_map=COLOR_MAP, opacity=0.6
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.scatter(
            filtered_df, x="Curricular units 2nd sem (enrolled)", y="Curricular units 2nd sem (approved)",
            color="Target_Label", size="Curricular units 2nd sem (grade)",
            title="2nd Semester: Enrolled vs Approved Units",
            color_discrete_map=COLOR_MAP, opacity=0.6
        )
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig = px.box(
            filtered_df, x="Target_Label", y="Curricular units 1st sem (evaluations)", color="Target_Label",
            title="1st Semester Evaluations by Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = px.box(
            filtered_df, x="Target_Label", y="Curricular units 2nd sem (evaluations)", color="Target_Label",
            title="2nd Semester Evaluations by Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        credited = (
            filtered_df.groupby("Target_Label")[
                ["Curricular units 1st sem (credited)", "Curricular units 2nd sem (credited)"]
            ]
            .mean()
            .reset_index()
        )
        credited.columns = ["Target", "1st Sem Credited", "2nd Sem Credited"]
        fig = px.bar(
            credited, x="Target", y=["1st Sem Credited", "2nd Sem Credited"],
            title="Average Credited Units by Semester and Status", barmode="group"
        )
        st.plotly_chart(fig, use_container_width=True)

    with c6:
        without_eval = (
            filtered_df.groupby("Target_Label")[
                ["Curricular units 1st sem (without evaluations)", "Curricular units 2nd sem (without evaluations)"]
            ]
            .mean()
            .reset_index()
        )
        without_eval.columns = ["Target", "1st Sem Without Eval", "2nd Sem Without Eval"]
        fig = px.bar(
            without_eval, x="Target", y=["1st Sem Without Eval", "2nd Sem Without Eval"],
            title="Average Units Without Evaluations by Status", barmode="group"
        )
        st.plotly_chart(fig, use_container_width=True)

with tab5:
    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(
            filtered_df, x="Target_Label", y="Unemployment rate", color="Target_Label",
            title="Unemployment Rate by Student Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.box(
            filtered_df, x="Target_Label", y="Inflation rate", color="Target_Label",
            title="Inflation Rate by Student Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig = px.box(
            filtered_df, x="Target_Label", y="GDP", color="Target_Label",
            title="GDP by Student Status", color_discrete_map=COLOR_MAP
        )
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = px.scatter_3d(
            filtered_df, x="Unemployment rate", y="Inflation rate", z="GDP",
            color="Target_Label", title="Economic Indicators 3D",
            color_discrete_map=COLOR_MAP, opacity=0.7
        )
        st.plotly_chart(fig, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        tuition_status = filtered_df.groupby(["Tuition_Label", "Target_Label"]).size().reset_index(name="Count")
        fig = px.bar(
            tuition_status, x="Tuition_Label", y="Count", color="Target_Label",
            title="Tuition Fees Status by Student Outcome",
            color_discrete_map=COLOR_MAP, barmode="group"
        )
        st.plotly_chart(fig, use_container_width=True)

    with c6:
        scholarship_status = filtered_df.groupby(["Scholarship_Label", "Target_Label"]).size().reset_index(name="Count")
        fig = px.bar(
            scholarship_status, x="Scholarship_Label", y="Count", color="Target_Label",
            title="Scholarship Holder by Student Outcome",
            color_discrete_map=COLOR_MAP, barmode="group"
        )
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.markdown("### 📋 Data Summary")
st.dataframe(filtered_df.describe(), use_container_width=True)

st.markdown("---")
st.caption("University Student Performance Analysis Dashboard | Built with Streamlit & Plotly")