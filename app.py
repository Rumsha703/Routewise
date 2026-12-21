import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from routing import make_problem, nearest_neighbour, ortools_routes, total_km

st.set_page_config(page_title="RouteWise", layout="wide")
st.title("RouteWise delivery planner")
st.caption("Synthetic customers and straight-line distances. For demonstration only.")

with st.sidebar.form("scenario"):
    customers = st.slider("Customers", 5, 80, 30)
    capacity = st.slider("Van capacity (units)", 10, 100, 40)
    seed = st.number_input("Scenario number", 0, 999, 0)
    seconds = st.slider("Optimiser time limit (seconds)", 1, 20, 3)
    st.form_submit_button("Plan routes")

problem = make_problem(customers, capacity, int(seed))
with st.spinner("Planning routes"):
    plans = {"OR-Tools": ortools_routes(problem, seconds),
             "Nearest neighbour": nearest_neighbour(problem)}
km = {name: total_km(problem, r) for name, r in plans.items()}
base, best = km["Nearest neighbour"], km["OR-Tools"]

a, b, c = st.columns(3)
a.metric("Nearest neighbour", f"{base:.1f} km")
b.metric("OR-Tools", f"{best:.1f} km", f"{best - base:.1f} km", delta_color="inverse")
c.metric("Distance saved", f"{(base - best) / base:.1%}")

name = st.radio("Show routes from", list(plans), horizontal=True)
fig, rows = go.Figure(), []
for van, route in enumerate(plans[name], 1):
    path = [0] + route + [0]
    fig.add_scatter(x=[problem.points[i][1] for i in path],
                    y=[problem.points[i][0] for i in path],
                    mode="lines+markers", name=f"Van {van}",
                    text=["Depot" if i == 0 else f"Customer {i}" for i in path])
    load = sum(problem.demands[i] for i in route)
    rows.append({"Van": van, "Load": load, "Used": f"{load / capacity:.0%}",
                 "Distance (km)": round(total_km(problem, [route]), 1),
                 "Stop order": " > ".join(map(str, route))})
fig.add_scatter(x=[problem.points[0][1]], y=[problem.points[0][0]], name="Depot",
                mode="markers", marker=dict(size=18, symbol="square", color="black"))
fig.update_layout(height=600, xaxis_title="Longitude", yaxis_title="Latitude")
fig.update_yaxes(scaleanchor="x", scaleratio=1.6)
st.plotly_chart(fig)
table = pd.DataFrame(rows)
st.dataframe(table, hide_index=True)
st.download_button("Download plan (CSV)", table.to_csv(index=False), "route_plan.csv")
