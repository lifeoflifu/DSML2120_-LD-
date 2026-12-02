import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Friendship Network", layout="wide")
st.caption("DSML 2120 · Lab 6.1 · Lifu Deng")
st.title("Friendship network in a college class")

# Each pair is one mutual friendship. Canvas lists 16 pairs.
friendships = [
    ("Alice", "Bob"), ("Alice", "Charlie"), ("Bob", "Charlie"),
    ("Charlie", "Diana"), ("Diana", "Eve"), ("Bob", "Diana"),
    ("Frank", "Eve"), ("Eve", "Ian"), ("Diana", "Ian"),
    ("Ian", "Grace"), ("Grace", "Hannah"), ("Hannah", "Jack"),
    ("Grace", "Jack"), ("Charlie", "Frank"), ("Alice", "Eve"),
    ("Bob", "Jack"),
]
graph = nx.Graph()
graph.add_nodes_from(sorted({person for pair in friendships for person in pair}))
graph.add_edges_from(friendships)

betweenness = nx.betweenness_centrality(graph)
closeness = nx.closeness_centrality(graph)
communities = sorted(nx.community.greedy_modularity_communities(graph), key=min)
group_number = {
    name: index for index, members in enumerate(communities, start=1)
    for name in members
}
scores = pd.DataFrame({
    "Student": list(graph),
    "Degree": [graph.degree[name] for name in graph],
    "Betweenness": [betweenness[name] for name in graph],
    "Closeness": [closeness[name] for name in graph],
    "Group": [group_number[name] for name in graph],
}).sort_values(["Degree", "Betweenness"], ascending=False)

# Keep the same positions in both views so individual friendships can be traced.
positions = nx.spring_layout(graph, seed=21)
st.write("Ten students share 16 friendships. Each line connects two friends. "
         "Hover over a student to see their direct friends.")
view = st.radio("Color students by", ["Friendship group", "Influence"], horizontal=True)
figure = go.Figure()
edge_x, edge_y = [], []
for first, second in graph.edges:
    edge_x.extend([positions[first][0], positions[second][0], None])
    edge_y.extend([positions[first][1], positions[second][1], None])
figure.add_scatter(x=edge_x, y=edge_y, mode="lines", line=dict(color="#89949D", width=2),
                   hoverinfo="skip", showlegend=False)

leader = max(closeness, key=closeness.get)
if view == "Friendship group":
    colors = ["#007D77", "#7154A4", "#266AB3"]
    categories = [(f"Group {i}", sorted(members), colors[i - 1], "circle")
                  for i, members in enumerate(communities, start=1)]
else:
    categories = [
        ("Other students", sorted(set(graph) - {leader}), "#688798", "circle"),
        ("Highest closeness", [leader], "#C7530B", "diamond"),
    ]

for label, members, color, symbol in categories:
    figure.add_scatter(
        x=[positions[n][0] for n in members], y=[positions[n][1] for n in members],
        mode="markers+text", text=members, textposition="top center",
        name=label, marker=dict(size=22, color=color, symbol=symbol),
        customdata=[", ".join(sorted(graph.neighbors(n))) for n in members],
        hovertemplate="<b>%{text}</b><br>Friends: %{customdata}<extra></extra>",
    )
figure.update_xaxes(visible=False, range=[-1.18, 1.25], fixedrange=True)
figure.update_yaxes(visible=False, range=[-.61, .59], fixedrange=True)
figure.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10),
                     legend=dict(orientation="h", y=-.02), dragmode=False)
st.plotly_chart(figure, width="stretch", config={"displayModeBar": False})

st.subheader("How the students compare")
st.write("Degree counts direct friends. Betweenness measures how often a student "
         "lies on shortest paths between other students. Closeness is the reciprocal "
         "of the average number of friendship steps to everyone else.")
top_degree = scores["Degree"].max()
tied = sorted(scores.loc[scores["Degree"] == top_degree, "Student"])
names = ", ".join(tied[:-1]) + ", and " + tied[-1]
st.write(f"{names} tie for highest degree. Each has {top_degree} direct friends.")
st.dataframe(scores, hide_index=True, width="stretch", column_config={
    name: st.column_config.NumberColumn(format="%.3f")
    for name in ["Betweenness", "Closeness"]
})

st.subheader("Friendship groups")
st.write("The lesson’s greedy modularity algorithm groups students whose friendships "
         "are concentrated within the group. A student can still have friends in other groups.")
for index, members in enumerate(communities, start=1):
    st.markdown(f"**Group {index}** · {', '.join(sorted(members))}")

st.subheader("Spreading a message")
st.write("Bob can reach the rest of the class in an average of 1.56 friendship steps, "
         "the shortest average in this network. His friendship with Jack gives him "
         "a two-step route to Hannah. Bob also has the highest betweenness (0.250). "
         "These results make him a strong starting point if friends pass a message along.")
st.caption("AI assistance was used for coding support and organizing this lab.")
