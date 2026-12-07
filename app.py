import pandas as pd
import altair as alt
import streamlit as st

TEAM = "Amare Price, Manas Patkar, Arghawan Nazari, Humza Ahmed, Kushmita Kaur"

st.set_page_config(page_title="Virginia & DC Flight Reliability", layout="wide")


@st.cache_data
def load_data():
    df = pd.read_csv("data/flights_clean.csv", parse_dates=["FlightDate"])
    df["Completed"] = (df["Cancelled"] == 0) & (df["Diverted"] == 0)
    df["OnTime"] = df["Completed"] & (df["ArrDelay"] < 15)
    return df


df = load_data()

# Header
st.title("Virginia & DC Flight Reliability Explorer")
st.caption(f"Team: {TEAM}")
st.write(
    "This app shows how reliable flights are out of IAD, DCA, ORF and RIC. "
    "Use the sidebar to pick airports, airlines and dates, and every number, "
    "chart and table on the page updates to match. On time means arriving less than 15 minutes late."
)

# Widgets
st.sidebar.header("Filters")
airports = sorted(df["Origin"].unique())
sel_airports = st.sidebar.multiselect("Origin airport", airports, default=airports)

airlines = sorted(df["Carrier"].unique())
sel_airlines = st.sidebar.multiselect("Airline", airlines, default=airlines)

dmin, dmax = df["FlightDate"].min().date(), df["FlightDate"].max().date()
sel_dates = st.sidebar.slider("Date range", min_value=dmin, max_value=dmax, value=(dmin, dmax))

f = df[
    df["Origin"].isin(sel_airports)
    & df["Carrier"].isin(sel_airlines)
    & (df["FlightDate"].dt.date >= sel_dates[0])
    & (df["FlightDate"].dt.date <= sel_dates[1])
]
comp = f[f["Completed"]]

if f.empty or comp.empty:
    st.warning("No flights match these filters. Try selecting more airports, airlines or dates.")
    st.stop()

# Summary numbers
c1, c2, c3, c4 = st.columns(4)
c1.metric("Scheduled flights", f"{len(f):,}")
c2.metric("On time (completed flights)", f"{comp['OnTime'].mean() * 100:.1f}%")
c3.metric("Cancelled", f"{f['Cancelled'].mean() * 100:.1f}%")
c4.metric("Average arrival delay", f"{comp['ArrDelay'].mean():.1f} min")

# Charts
left, right = st.columns(2)

with left:
    st.subheader("On-time % by airport")
    by_airport = (
        comp.groupby("Origin")["OnTime"].mean().mul(100).round(1).reset_index(name="OnTimePct")
    )
    chart1 = (
        alt.Chart(by_airport)
        .mark_bar()
        .encode(
            x=alt.X("Origin:N", title="Airport", sort="-y"),
            y=alt.Y("OnTimePct:Q", title="On-time %", scale=alt.Scale(domain=[0, 100])),
            tooltip=["Origin", "OnTimePct"],
        )
    )
    st.altair_chart(chart1, width="stretch")

with right:
    st.subheader("Average arrival delay by scheduled departure hour")
    by_hour = comp.groupby("DepHour")["ArrDelay"].agg(["mean", "count"]).reset_index()
    by_hour = by_hour[by_hour["count"] >= 20]  # hide hours with too few flights
    by_hour["mean"] = by_hour["mean"].round(1)
    chart2 = (
        alt.Chart(by_hour)
        .mark_bar()
        .encode(
            x=alt.X("DepHour:O", title="Scheduled departure hour (0 to 23)"),
            y=alt.Y("mean:Q", title="Avg arrival delay (min)"),
            tooltip=["DepHour", "mean", "count"],
        )
    )
    st.altair_chart(chart2, width="stretch")

st.subheader("Daily on-time % with 7-day average")
daily = comp.groupby("FlightDate")["OnTime"].mean().mul(100).reset_index(name="Daily")
daily["7-day average"] = daily["Daily"].rolling(7, min_periods=1).mean()
daily_long = daily.melt("FlightDate", var_name="Series", value_name="OnTimePct")
chart3 = (
    alt.Chart(daily_long)
    .mark_line()
    .encode(
        x=alt.X("FlightDate:T", title="Date"),
        y=alt.Y("OnTimePct:Q", title="On-time %", scale=alt.Scale(domain=[0, 100])),
        color=alt.Color("Series:N", title=""),
        opacity=alt.condition(alt.datum.Series == "Daily", alt.value(0.35), alt.value(1.0)),
    )
)
st.altair_chart(chart3, width="stretch")

# Summary table
st.subheader("Airline summary")
table = (
    f.groupby("Carrier")
    .apply(
        lambda g: pd.Series(
            {
                "Scheduled flights": len(g),
                "On-time %": round(g.loc[g["Completed"], "OnTime"].mean() * 100, 1),
                "Cancelled %": round(g["Cancelled"].mean() * 100, 1),
                "Avg arrival delay (min)": round(g.loc[g["Completed"], "ArrDelay"].mean(), 1),
            }
        ),
        include_groups=False,
    )
    .sort_values("On-time %", ascending=False)
    .reset_index()
)
st.dataframe(table, width="stretch", hide_index=True)
