import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# =====================================================
# PAGE CONFIG & CUSTOM CSS
# =====================================================

st.set_page_config(
    page_title="AirGuard AI",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    """
    <style>
        .stApp {
            background-color: #0B1120;
            color: #F8FAFC;
        }
        .hero {
            background: linear-gradient(135deg, #132238 0%, #0F172A 100%);
            border: 1px solid #26394E;
            border-radius: 12px;
            padding: 24px 28px;
            margin-bottom: 24px;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 4px;
        }
        .hero-subtitle {
            font-size: 1rem;
            color: #94A3B8;
        }
        .section-title {
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            color: #38BDF8;
            text-transform: uppercase;
            margin-top: 24px;
            margin-bottom: 12px;
            border-bottom: 1px solid #26394E;
            padding-bottom: 6px;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# CONFIGURATION (Environment Variables)
# =====================================================

ROOT = Path(__file__).resolve().parent

load_dotenv(ROOT / ".env")

DB_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD", ""),
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "5433")),
    database=os.getenv("DB_NAME", "airguard_db")
)

API = os.getenv(
    "AIRGUARD_API_URL",
    "http://127.0.0.1:8000"
)


# =====================================================
# DATA & HELPER FUNCTIONS
# =====================================================

@st.cache_resource
def db():
    return create_engine(
        DB_URL,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5}
    )


@st.cache_data(ttl=300)
def observations():
    try:
        engine = db()
        query = """
            SELECT city, reading_time, aqi, pm25, pm10
            FROM public.air_quality
            ORDER BY reading_time ASC
        """
        df = pd.read_sql(query, engine)
        if not df.empty:
            df["reading_time"] = pd.to_datetime(df["reading_time"])
        return df, None
    except Exception as e:
        return pd.DataFrame(), str(e)


@st.cache_data(ttl=30)
def get_forecast(city, horizon):
    url = f"{API.rstrip('/')}/forecast/{city}"

    # Try the two possible FastAPI parameter names.
    parameter_names = [
        "horizon",
        "horizon_hours"
    ]

    errors = []

    for parameter_name in parameter_names:
        try:
            response = requests.get(
                url,
                params={parameter_name: horizon},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            if not isinstance(data, dict):
                errors.append(f"{parameter_name}: Invalid JSON response")
                continue

            returned_horizon = data.get("horizon_hours")

            if returned_horizon is None:
                errors.append(f"{parameter_name}: Missing horizon_hours")
                continue

            if int(returned_horizon) != int(horizon):
                errors.append(
                    f"{parameter_name}: Requested {horizon}h, "
                    f"received {returned_horizon}h"
                )
                continue

            if "predicted_pm25" not in data:
                errors.append(f"{parameter_name}: Missing predicted_pm25")
                continue

            if "current_pm25" not in data:
                errors.append(f"{parameter_name}: Missing current_pm25")
                continue

            # Correct forecast received.
            return data, None

        except requests.RequestException as error:
            errors.append(f"{parameter_name}: {error}")

        except (ValueError, TypeError) as error:
            errors.append(f"{parameter_name}: {error}")

    return None, (
        "Unable to retrieve the requested forecast.\n"
        + "\n".join(errors)
    )


def risk(aqi):
    if pd.isna(aqi):
        return "Unknown", "No valid AQI reading available."
    aqi = float(aqi)
    if aqi <= 50:
        return "Good", "Air quality is satisfactory with little or no risk."
    elif aqi <= 100:
        return "Moderate", "Acceptable air quality; sensitive individuals should consider limiting prolonged outdoor exertion."
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups", "Members of sensitive groups may experience health effects."
    elif aqi <= 200:
        return "Unhealthy", "Everyone may begin to experience health effects; reduce prolonged outdoor exertion."
    elif aqi <= 300:
        return "Very Unhealthy", "Health alert: everyone may experience more serious health effects."
    else:
        return "Hazardous", "Health warnings of emergency conditions; avoid all outdoor physical activity."


def safe_number(value, decimals=1):
    if pd.isna(value):
        return "N/A"
    return f"{float(value):.{decimals}f}"


def chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#132238",
        plot_bgcolor="#132238",
        font=dict(color="#CBD5E1"),
        title_font=dict(color="#F8FAFC", size=18),
        margin=dict(l=30, r=30, t=65, b=35),
        height=380
    )

    fig.update_xaxes(gridcolor="#26394E")
    fig.update_yaxes(gridcolor="#26394E")

    st.plotly_chart(fig, use_container_width=True)


def header(title, subtitle):
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-title">{title}</div>
            <div class="hero-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section(title):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("🌍 AirGuard AI")
st.sidebar.caption("ENVIRONMENTAL INTELLIGENCE PLATFORM")
st.sidebar.divider()

pages = [
    "🏠 Executive Overview",
    "📈 Pollution Intelligence",
    "🤖 ML Forecast Intelligence",
    "❤️ Health Risk Intelligence",
    "🏙️ City Decision Intelligence",
    "⚙️ Diagnostics"
]

page = st.sidebar.radio("NAVIGATION", pages)

st.sidebar.divider()


# =====================================================
# LOAD DATA AND FILTERS
# =====================================================

df, error = observations()

if error:
    st.error(f"Database Connection Error: {error}")

cities = []

if not df.empty:
    cities = sorted(df["city"].dropna().unique().tolist())

city = None

if cities:
    city = st.sidebar.selectbox("📍 Select City", cities)

horizon = st.sidebar.selectbox(
    "⏳ Forecast Horizon",
    [1, 6, 24],
    format_func=lambda x: f"{x} Hours"
)

if st.sidebar.button("🔄 Refresh Data", use_container_width=True):
    observations.clear()
    get_forecast.clear()
    st.rerun()

local = pd.DataFrame()

if city:
    local = df[df["city"] == city].sort_values("reading_time")

st.sidebar.divider()

if error:
    st.sidebar.error("Database Disconnected")
else:
    st.sidebar.success("PostgreSQL Connected")


# =====================================================
# DASHBOARD 1: EXECUTIVE OVERVIEW
# =====================================================

if page == pages[0]:

    header(
        "🌍 Executive Overview",
        "Urban air quality monitoring and insights"
    )

    if local.empty:
        st.warning("No air quality readings available.")

    else:
        latest = local.iloc[-1]

        section("LATEST AIR QUALITY")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Air Quality Index",
            safe_number(latest["aqi"])
        )

        c2.metric(
            "PM2.5",
            safe_number(latest["pm25"]) + " µg/m³"
        )

        c3.metric(
            "PM10",
            safe_number(latest["pm10"]) + " µg/m³"
        )

        c4.metric("Total Readings", len(local))

        st.caption(
            f"Latest Observation: {latest['reading_time']}"
        )

        category, advice = risk(latest["aqi"])

        st.info(f"**AQI Status: {category}**\n\n{advice}")

        section("POLLUTION OVERVIEW")

        left, right = st.columns(2)

        with left:
            fig = px.line(
                local,
                x="reading_time",
                y="aqi",
                title="AQI Trend Over Time",
                color_discrete_sequence=["#38BDF8"]
            )
            chart(fig)

        with right:
            average = df.groupby(
                "city",
                as_index=False
            )["aqi"].mean()

            fig = px.bar(
                average,
                x="city",
                y="aqi",
                title="Average AQI by City",
                color="aqi",
                color_continuous_scale="Turbo"
            )
            chart(fig)

        section("LATEST CITY READINGS")

        latest_cities = (
            df.sort_values("reading_time")
            .groupby("city")
            .tail(1)
        )

        st.dataframe(
            latest_cities,
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# DASHBOARD 2: POLLUTION INTELLIGENCE
# =====================================================

elif page == pages[1]:

    header(
        "📈 Pollution Intelligence",
        "Explore hourly, daily and historical patterns"
    )

    if local.empty:
        st.warning("No historical data available.")

    else:
        section("POLLUTION EXPLORER")

        start = local["reading_time"].dt.date.min()
        end = local["reading_time"].dt.date.max()

        col1, col2 = st.columns(2)

        with col1:
            dates = st.date_input(
                "Select Date Range",
                (start, end),
                min_value=start,
                max_value=end
            )

        with col2:
            pollutant = st.selectbox(
                "Select Pollutant",
                ["aqi", "pm25", "pm10"]
            )

        filtered = local.copy()

        if isinstance(dates, (tuple, list)) and len(dates) == 2:
            filtered = filtered[
                filtered["reading_time"].dt.date.between(
                    dates[0],
                    dates[1]
                )
            ]

        if filtered.empty:
            st.warning("No records for the selected dates.")

        else:
            fig = px.line(
                filtered,
                x="reading_time",
                y=pollutant,
                title=f"{pollutant.upper()} Trend",
                color_discrete_sequence=["#38BDF8"]
            )
            chart(fig)

            filtered = filtered.copy()
            filtered["Hour"] = filtered["reading_time"].dt.hour
            filtered["Day"] = filtered["reading_time"].dt.day_name()

            left, right = st.columns(2)

            with left:
                hourly = filtered.groupby(
                    "Hour",
                    as_index=False
                )["aqi"].mean()

                fig = px.bar(
                    hourly,
                    x="Hour",
                    y="aqi",
                    title="Hourly AQI Pattern",
                    color_discrete_sequence=["#2DD4BF"]
                )
                chart(fig)

            with right:
                daily = filtered.groupby(
                    "Day",
                    as_index=False
                )["aqi"].mean()

                fig = px.bar(
                    daily,
                    x="Day",
                    y="aqi",
                    title="Day-wise Pollution",
                    color_discrete_sequence=["#818CF8"]
                )
                chart(fig)

            st.download_button(
                "📥 Download Data",
                filtered.to_csv(index=False),
                file_name="airguard_data.csv",
                mime="text/csv"
            )


# =====================================================
# DASHBOARD 3: ML FORECAST INTELLIGENCE
# =====================================================

elif page == pages[2]:

    header(
        "🤖 ML Forecast Intelligence",
        "Random Forest powered PM2.5 forecasting"
    )

    if not city:
        st.warning("Select a city to view predictions.")

    else:
        data, api_error = get_forecast(city, horizon)

        if api_error:
            st.error(api_error)

        else:
            section("AI PREDICTION SUMMARY")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Current PM2.5",
                f"{float(data['current_pm25']):.2f} µg/m³"
            )

            c2.metric(
                "Predicted PM2.5",
                f"{float(data['predicted_pm25']):.2f} µg/m³"
            )

            c3.metric(
                "Forecast Horizon",
                f"{data['horizon_hours']} Hours"
            )

            st.success(
                f"✅ {data['horizon_hours']}-Hour Forecast Generated"
            )

            col1, col2 = st.columns(2)

            with col1:
                st.info(
                    f"**Model:** {data.get('model', 'N/A')}\n\n"
                    f"**Latest Reading:** "
                    f"{data.get('latest_reading_time', 'N/A')}"
                )

            with col2:
                st.info(
                    f"**Forecast Time:** "
                    f"{data.get('forecast_time', 'N/A')}\n\n"
                    f"**Selected City:** {data.get('city', city)}"
                )

            section("FORECAST COMPARISON")

            forecast_df = pd.DataFrame({
                "Type": [
                    "Current PM2.5",
                    "Predicted PM2.5"
                ],
                "PM2.5": [
                    float(data["current_pm25"]),
                    float(data["predicted_pm25"])
                ]
            })

            fig = px.bar(
                forecast_df,
                x="Type",
                y="PM2.5",
                color="Type",
                title="Current vs Predicted PM2.5",
                color_discrete_sequence=[
                    "#38BDF8",
                    "#2DD4BF"
                ]
            )

            chart(fig)

            st.caption(
                "Predictions are model estimates, "
                "not measured future pollution."
            )


# =====================================================
# DASHBOARD 4: HEALTH RISK INTELLIGENCE
# =====================================================

elif page == pages[3]:

    header(
        "❤️ Health Risk Intelligence",
        "Pollution severity and outdoor activity guidance"
    )

    if local.empty:
        st.warning("No AQI readings available.")

    else:
        valid = local.dropna(subset=["aqi"]).copy()

        if valid.empty:
            st.warning("No valid AQI readings.")

        else:
            elevated = int((valid["aqi"] > 100).sum())
            percentage = (elevated / len(valid)) * 100

            c1, c2, c3 = st.columns(3)

            c1.metric("Elevated Readings", elevated)
            c2.metric("Elevated Percentage", f"{percentage:.1f}%")
            c3.metric("Valid Readings", len(valid))

            category, advice = risk(valid.iloc[-1]["aqi"])

            st.warning(
                f"**AQI Category: {category}**\n\n{advice}"
            )

            section("HEALTH RISK DISTRIBUTION")

            valid["AQI Category"] = valid["aqi"].apply(
                lambda x: risk(x)[0]
            )

            fig = px.pie(
                valid,
                names="AQI Category",
                hole=0.55,
                title="AQI Severity Distribution",
                color_discrete_sequence=[
                    "#34D399",
                    "#FACC15",
                    "#FB923C",
                    "#F87171",
                    "#C084FC",
                    "#FB7185"
                ]
            )

            chart(fig)

            st.caption(
                "These are environmental indicators, "
                "not individual medical risk assessments."
            )


# =====================================================
# DASHBOARD 5: CITY DECISION INTELLIGENCE
# =====================================================

elif page == pages[4]:

    header(
        "🏙️ City Decision Intelligence",
        "Operational monitoring and environmental decisions"
    )

    if df.empty:
        st.warning("No city data available.")

    else:
        clean = df.dropna(subset=["aqi"])

        if clean.empty:
            st.warning("No valid AQI readings available.")

        else:
            summary = clean.groupby(
                "city",
                as_index=False
            ).agg(
                avg_aqi=("aqi", "mean"),
                peak_aqi=("aqi", "max"),
                readings=("aqi", "size"),
                latest=("reading_time", "max")
            )

            elevated_share = clean.groupby("city")[
                "aqi"
            ].apply(
                lambda x: (x > 100).mean()
            )

            summary["elevated_share"] = (
                summary["city"].map(elevated_share)
            )

            def recommend_action(row):
                if row["elevated_share"] > 0.5:
                    return "Investigate elevated readings"

                if row["peak_aqi"] > 150:
                    return "Review high AQI events"

                return "Routine monitoring"

            summary["Suggested Action"] = summary.apply(
                recommend_action,
                axis=1
            )

            section("CITY MONITORING SUMMARY")

            c1, c2, c3 = st.columns(3)

            c1.metric("Monitored Cities", len(summary))

            c2.metric(
                "Cities with Peak AQI > 150",
                int((summary["peak_aqi"] > 150).sum())
            )

            c3.metric(
                "Total Valid Readings",
                len(clean)
            )

            fig = px.bar(
                summary,
                x="city",
                y="elevated_share",
                color="elevated_share",
                title="Elevated Pollution Share by City",
                color_continuous_scale="Turbo"
            )

            chart(fig)

            section("CITY ACTION REGISTER")

            st.dataframe(
                summary,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "These are illustrative monitoring "
                "recommendations, not official "
                "government intervention criteria."
            )


# =====================================================
# DASHBOARD 6: DIAGNOSTICS
# =====================================================

elif page == pages[5]:

    header(
        "⚙️ Diagnostics",
        "System health, database status and data summary"
    )

    section("CONNECTION STATUS")

    if error:
        st.error(f"Database Disconnected: {error}")
    else:
        st.success("PostgreSQL Connected")

    section("DATASET OVERVIEW")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Rows", len(df))
    c2.metric("Cities Tracked", len(cities))
    c3.metric("Columns", len(df.columns) if not df.empty else 0)

    if not df.empty:
        section("MISSING VALUES")
        st.dataframe(
            df.isna().sum().reset_index().rename(
                columns={"index": "Column", 0: "Missing Count"}
            ),
            use_container_width=True,
            hide_index=True
        )