import base64
import os
import folium
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Graph Matrix Pro",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)


def get_image_data_uri(photo_path: str) -> str:
    """Converts a local image file into a base64 data URI for centered HTML rendering."""
    ext = os.path.splitext(photo_path)[1].lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else (ext or "png")
    with open(photo_path, "rb") as img_file:
        encoded = base64.b64encode(img_file.read()).decode("utf-8")
    return f"data:image/{mime};base64,{encoded}"


def make_avatar_data_uri(name: str, accent: str = "#E86A2C") -> str:
    """Generates a dark-themed SVG avatar with initials if a local photo is unavailable."""
    parts = [p[0].upper() for p in name.strip().split() if p]
    initials = "".join(parts[:2]) or "GM"
    first_name = name.split()[0] if name.split() else "Member"
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="180" height="215" viewBox="0 0 180 215">
        <defs>
            <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#141C24"/>
                <stop offset="100%" stop-color="#22303F"/>
            </linearGradient>
        </defs>
        <rect width="180" height="215" rx="18" fill="url(#bg)"/>
        <circle cx="90" cy="82" r="38" fill="{accent}" opacity="0.92"/>
        <text x="90" y="94" text-anchor="middle" fill="#FFFFFF" font-family="Arial, sans-serif" font-size="28" font-weight="bold">{initials}</text>
        <rect x="26" y="140" width="128" height="5" rx="2.5" fill="{accent}" opacity="0.75"/>
        <text x="90" y="168" text-anchor="middle" fill="#F3F6F9" font-family="Arial, sans-serif" font-size="13" font-weight="bold">{first_name}</text>
        <text x="90" y="187" text-anchor="middle" fill="#9AA7B4" font-family="Arial, sans-serif" font-size="10">Graph Matrix Pro</text>
    </svg>
    """.strip()
    encoded = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return f"data:image/svg+xml;base64,{encoded}"


def render_member_avatar(member: dict):
    """Displays a centered local member photo if found, otherwise renders a centered SVG avatar."""
    photo_path = member.get("photo")
    if photo_path and os.path.isfile(photo_path):
        uri = get_image_data_uri(photo_path)
    else:
        uri = make_avatar_data_uri(member["name"], member.get("accent", "#E86A2C"))

    st.markdown(
        f'<div style="display:flex; justify-content:center; align-items:center; width:100%; margin-bottom:14px;">'
        f'<img src="{uri}" style="width:180px; height:215px; object-fit:cover; object-position:center top; '
        f'border-radius:18px; box-shadow:0 6px 16px rgba(0,0,0,0.42); border:2px solid rgba(232,106,44,0.45);"/>'
        f'</div>',
        unsafe_allow_html=True
    )


# --- CUSTOM CSS (Dark Slate & Terracotta Theme) ---
st.markdown("""
<style>
    .stApp {
        background-color: #0F141A;
        color: #F3F6F9;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0B0F14 0%, #141B24 100%);
        color: #F3F6F9;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    section[data-testid="stSidebar"] * {
        color: #F3F6F9;
    }
    .sidebar-brand {
        font-size: 18px;
        font-weight: 800;
        line-height: 1.25;
        margin-bottom: 4px;
        color: #FFFFFF !important;
    }
    .sidebar-sub {
        font-size: 12px;
        color: #9AA7B4 !important;
        margin-bottom: 14px;
    }
    .top-banner {
        background: linear-gradient(120deg, #16202A 0%, #243342 52%, #E86A2C 100%);
        padding: 14px 22px;
        border-radius: 14px;
        margin-bottom: 20px;
        color: #FFFFFF;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;
    }
    .banner-pill {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.25);
        color: #FFFFFF;
        font-size: 12px;
        font-weight: 700;
        padding: 5px 12px;
        border-radius: 999px;
    }
    .orange-divider {
        height: 3px;
        background: linear-gradient(90deg, #E86A2C 0%, #F39C6B 100%);
        border: none;
        border-radius: 999px;
        margin-top: -6px;
        margin-bottom: 18px;
    }
    .panel-card {
        background-color: #171E27;
        padding: 20px 22px;
        border-radius: 16px;
        border: 1px solid #26313F;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28);
        margin-bottom: 16px;
    }
    div.stButton > button {
        background-color: #E86A2C;
        color: #FFFFFF !important;
        font-weight: 700;
        border-radius: 10px;
        border: none;
        width: 100%;
        padding: 10px 14px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(232, 106, 44, 0.35);
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        background-color: #CF571D;
        color: #FFFFFF !important;
        transform: translateY(-1px);
    }
    .profile-card {
        background-color: #171E27;
        padding: 20px 18px;
        border-radius: 16px;
        border: 1px solid #26313F;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28);
        height: 100%;
    }
    .profile-name {
        font-size: 17px;
        font-weight: 800;
        margin: 4px 0 4px 0;
        color: #FFFFFF;
        text-align: center;
    }
    .profile-nim {
        font-size: 13px;
        font-weight: 700;
        color: #9AA7B4;
        margin-bottom: 10px;
        text-align: center;
    }
    .role-badge {
        background-color: rgba(232, 106, 44, 0.16);
        color: #FF9A66;
        border: 1px solid rgba(232, 106, 44, 0.45);
        padding: 6px 12px;
        border-radius: 18px;
        font-size: 12px;
        font-weight: 700;
        display: block;
        text-align: center;
        margin: 0 auto 12px auto;
    }
    .contrib-list {
        font-size: 13.5px;
        color: #DCE3EA;
        padding-left: 18px;
        margin-bottom: 0;
    }
    .contrib-list li {
        margin-bottom: 5px;
    }
    .legend-row {
        background-color: #121820;
        border: 1px solid #26313F;
        border-radius: 10px;
        padding: 8px 14px;
        font-size: 12.5px;
        font-weight: 600;
        margin-top: 10px;
        color: #E6EDF3;
    }
    .footer {
        text-align: center;
        font-size: 12px;
        font-weight: 700;
        color: #8D99A6;
        margin-top: 40px;
        padding-top: 16px;
        border-top: 1px solid #232D3B;
    }
    div[data-testid="stAlert"] {
        background-color: #1A222D !important;
        border-radius: 12px !important;
        border: 1px solid #2D3A4B !important;
        color: #F3F6F9 !important;
    }
    button[data-baseweb="tab"],
    button[data-baseweb="tab"] p,
    button[data-baseweb="tab"] div,
    button[data-baseweb="tab"] span {
        color: #E6EDF3 !important;
        font-weight: 700 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"],
    button[data-baseweb="tab"][aria-selected="true"] p,
    button[data-baseweb="tab"][aria-selected="true"] div,
    button[data-baseweb="tab"][aria-selected="true"] span {
        color: #FF8A4C !important;
        border-bottom-color: #E86A2C !important;
    }
    h1, h2, h3, h4, p, label, .stMarkdown {
        color: #F3F6F9;
    }
</style>
""", unsafe_allow_html=True)

# --- JAVA ISLAND CITIES (VERTICES) & ROAD CONNECTIONS (WEIGHTED EDGES IN KM) ---
JAVA_CITIES = {
    "Serang": (-6.1200, 106.1503),
    "Tangerang": (-6.1783, 106.6319),
    "Jakarta": (-6.2088, 106.8456),
    "Bekasi": (-6.2383, 106.9756),
    "Depok": (-6.4025, 106.7942),
    "Bogor": (-6.5971, 106.8060),
    "Sukabumi": (-6.9278, 106.9300),
    "Karawang": (-6.3227, 107.3376),
    "Purwakarta": (-6.5569, 107.4433),
    "Cimahi": (-6.8841, 107.5413),
    "Bandung": (-6.9175, 107.6191),
    "Garut": (-7.2279, 107.9087),
    "Tasikmalaya": (-7.3274, 108.2207),
    "Cirebon": (-6.7320, 108.5523),
    "Tegal": (-6.8694, 109.1402),
    "Pekalongan": (-6.8898, 109.6746),
    "Kendal": (-6.9261, 110.2037),
    "Purwokerto": (-7.4244, 109.2302),
    "Semarang": (-6.9667, 110.4167),
    "Salatiga": (-7.3305, 110.5084),
    "Magelang": (-7.4797, 110.2178),
    "Yogyakarta": (-7.7956, 110.3695),
    "Surakarta (Solo)": (-7.5755, 110.8243),
    "Kudus": (-6.8048, 110.8405),
    "Pati": (-6.7559, 111.0380),
    "Rembang": (-6.7086, 111.3417),
    "Tuban": (-6.8976, 112.0649),
    "Lamongan": (-7.1167, 112.4167),
    "Madiun": (-7.6298, 111.5239),
    "Kediri": (-7.8480, 112.0178),
    "Blitar": (-8.0983, 112.1681),
    "Malang": (-7.9666, 112.6326),
    "Mojokerto": (-7.4722, 112.4336),
    "Sidoarjo": (-7.4478, 112.7183),
    "Surabaya": (-7.2575, 112.7521),
    "Pasuruan": (-7.6453, 112.9075),
    "Probolinggo": (-7.7543, 113.2159),
    "Jember": (-8.1721, 113.7008),
    "Banyuwangi": (-8.2192, 114.3691)
}

JAVA_ROADS = [
    ("Serang", "Tangerang", 65),
    ("Tangerang", "Jakarta", 28),
    ("Jakarta", "Bekasi", 24),
    ("Jakarta", "Depok", 32),
    ("Depok", "Bogor", 30),
    ("Bogor", "Sukabumi", 62),
    ("Bogor", "Bandung", 122),
    ("Sukabumi", "Bandung", 98),
    ("Bekasi", "Karawang", 42),
    ("Karawang", "Purwakarta", 34),
    ("Purwakarta", "Cimahi", 54),
    ("Cimahi", "Bandung", 12),
    ("Karawang", "Cirebon", 168),
    ("Bandung", "Garut", 65),
    ("Garut", "Tasikmalaya", 56),
    ("Bandung", "Cirebon", 130),
    ("Tasikmalaya", "Cirebon", 112),
    ("Tasikmalaya", "Purwokerto", 145),
    ("Cirebon", "Tegal", 74),
    ("Tegal", "Pekalongan", 64),
    ("Tegal", "Purwokerto", 108),
    ("Pekalongan", "Kendal", 62),
    ("Kendal", "Semarang", 30),
    ("Purwokerto", "Magelang", 135),
    ("Magelang", "Yogyakarta", 44),
    ("Magelang", "Salatiga", 52),
    ("Semarang", "Salatiga", 48),
    ("Semarang", "Kudus", 55),
    ("Kudus", "Pati", 24),
    ("Pati", "Rembang", 36),
    ("Rembang", "Tuban", 92),
    ("Tuban", "Lamongan", 52),
    ("Lamongan", "Surabaya", 46),
    ("Salatiga", "Surakarta (Solo)", 56),
    ("Yogyakarta", "Surakarta (Solo)", 65),
    ("Surakarta (Solo)", "Madiun", 112),
    ("Madiun", "Kediri", 78),
    ("Madiun", "Mojokerto", 118),
    ("Kediri", "Blitar", 43),
    ("Kediri", "Malang", 98),
    ("Blitar", "Malang", 76),
    ("Mojokerto", "Surabaya", 52),
    ("Mojokerto", "Sidoarjo", 38),
    ("Sidoarjo", "Surabaya", 25),
    ("Sidoarjo", "Pasuruan", 38),
    ("Pasuruan", "Malang", 54),
    ("Pasuruan", "Probolinggo", 40),
    ("Probolinggo", "Jember", 98),
    ("Jember", "Banyuwangi", 105),
]


def build_java_graph() -> nx.Graph:
    """Constructs the weighted undirected graph of Java Island cities and road distances."""
    G = nx.Graph()
    for city, coords in JAVA_CITIES.items():
        G.add_node(city, pos=coords)
    for u, v, dist in JAVA_ROADS:
        G.add_edge(u, v, weight=dist)
    return G


# --- HELPER FUNCTIONS FOR MENU 2 (MATRICES & DIJKSTRA) ---
def compute_undirected_unweighted_matrices(vertices: list, edges: list):
    """Computes Adjacency (A), Degree (D), Incidence (M), and Laplacian (L) matrices."""
    G_base = nx.Graph()
    G_base.add_nodes_from(vertices)
    unique_edges = []
    seen = set()
    for u, v, _ in edges:
        if u != v:
            pair = tuple(sorted((u, v)))
            if pair not in seen:
                seen.add(pair)
                unique_edges.append((u, v))
                G_base.add_edge(u, v)

    n = len(vertices)
    m = len(unique_edges)
    idx_map = {v: i for i, v in enumerate(vertices)}

    A = np.zeros((n, n), dtype=int)
    for u, v in unique_edges:
        i, j = idx_map[u], idx_map[v]
        A[i, j] = 1
        A[j, i] = 1

    degrees = A.sum(axis=1)
    D = np.diag(degrees)

    M = np.zeros((n, m), dtype=int)
    edge_labels = []
    for e_idx, (u, v) in enumerate(unique_edges):
        M[idx_map[u], e_idx] = 1
        M[idx_map[v], e_idx] = 1
        edge_labels.append(f"e{e_idx + 1}({u}-{v})")

    L = D - A

    df_A = pd.DataFrame(A, index=vertices, columns=vertices)
    df_D = pd.DataFrame(D, index=vertices, columns=vertices)
    df_M = pd.DataFrame(M, index=vertices, columns=edge_labels if m > 0 else ["No Edges"])
    df_L = pd.DataFrame(L, index=vertices, columns=vertices)

    return df_A, df_D, df_M, df_L


# --- HELPER FUNCTIONS FOR MENU 4 (GNN MESSAGE PASSING) ---
DEFAULT_GNN_NODES = ["v0", "v1", "v2", "v3", "v4", "v5"]
DEFAULT_GNN_EDGES = [
    ("v0", "v1"),
    ("v0", "v2"),
    ("v1", "v2"),
    ("v1", "v3"),
    ("v2", "v4"),
    ("v3", "v4"),
    ("v3", "v5"),
    ("v4", "v5"),
]
DEFAULT_GNN_FEATURES = np.array([
    [1.0, 0.2, 0.8],
    [0.4, 0.9, 0.3],
    [0.8, 0.5, 0.1],
    [0.2, 0.7, 0.9],
    [0.6, 0.1, 0.5],
    [0.9, 0.8, 0.4],
], dtype=float)


def run_mean_gnn(G: nx.Graph, H0: np.ndarray, num_layers: int = 2, include_self: bool = True):
    """Runs mean neighborhood aggregation across GNN layers."""
    nodes = list(G.nodes())
    node_idx = {node: i for i, node in enumerate(nodes)}

    H = H0.copy()
    layers = [H.copy()]
    step_logs = []

    for _ in range(1, num_layers + 1):
        H_next = np.zeros_like(H)
        layer_details = {}
        for i, node in enumerate(nodes):
            neighbors = list(G.neighbors(node))
            agg_nodes = ([node] + neighbors) if include_self else (neighbors if neighbors else [node])
            agg_indices = [node_idx[u] for u in agg_nodes]
            H_next[i] = np.mean(H[agg_indices], axis=0)
            layer_details[node] = {
                "agg_nodes": agg_nodes,
                "neighbor_vectors": {u: H[node_idx[u]].copy() for u in agg_nodes},
                "result": H_next[i].copy()
            }
        H = H_next
        layers.append(H.copy())
        step_logs.append(layer_details)

    return layers, step_logs


def format_vec(vec: np.ndarray) -> str:
    """Formats a 1D numerical feature vector cleanly."""
    return "[" + ", ".join(f"{val:.2f}" for val in vec) + "]"


# --- SESSION STATE ---
if "page" not in st.session_state:
    st.session_state.page = "Menu 1: Team"

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.markdown("""
        <div class="sidebar-brand">🌐 DISCRETE MATHEMATICS<br>FINAL PROJECT</div>
        <div class="sidebar-sub">Interactive Graph Theory & GNN Platform</div>
        <hr style="border-color:rgba(255,255,255,0.12);">
    """, unsafe_allow_html=True)

    if st.button("👥 Menu 1: Team", key="nav_m1"):
        st.session_state.page = "Menu 1: Team"
    if st.button("📊 Menu 2: Graph Visualization", key="nav_m2"):
        st.session_state.page = "Menu 2: Graph Visualization"
    if st.button("🗺️ Menu 3: Java Island Route", key="nav_m3"):
        st.session_state.page = "Menu 3: Java Island Route"
    if st.button("🧠 Menu 4: GNN Visualization", key="nav_m4"):
        st.session_state.page = "Menu 4: GNN Visualization"

    st.markdown("""
        <hr style="border-color:rgba(255,255,255,0.12); margin-top:20px;">
        <div style="font-size:12px; font-weight:700; margin-bottom:6px; color:#F39C6B;">GROUP: GRAPH MATRIX TEAM</div>
        <div style="font-size:12px; color:#D6E0EA; line-height:1.6;">
            • Samuel J. T. M. (021202600017)<br>
            • Meysya Rahmadiyah (021202600016)<br>
            • Abdi (021202600032)
        </div>
    """, unsafe_allow_html=True)

page = st.session_state.page

# =====================================================================
# MENU 1: TEAM
# =====================================================================
if page == "Menu 1: Team":
    st.markdown("""
        <div class="top-banner">
            <span style="font-weight:700; font-size:14px;">🌐 Discrete Mathematics Final Project • Interactive Graph Theory Web Application</span>
            <span class="banner-pill">Group Name: Graph Matrix Team</span>
        </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<h1 style='text-align:center; color:#FFFFFF; margin-bottom:4px;'>"
        "GRAPH MATRIX PRO: INTERACTIVE GRAPH THEORY & GNN VISUALIZER"
        "</h1>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align:center; font-size:16px; font-weight:700; color:#FF9A66; margin-bottom:24px;'>"
        "Group Name: Graph Matrix Team"
        "</p>",
        unsafe_allow_html=True
    )

    team = [
        {
            "name": "SAMUEL JUAN TRISNA MANURUNG",
            "nim": "021202600017",
            "role": "Project Manager, DevOps & GNN Module",
            "accent": "#E86A2C",
            "photo": "assetssamuel.jpg",
            "contributions": [
                "Coordinated project architecture, task scheduling, and GitHub repository management.",
                "Designed and implemented Menu 4 (Graph Neural Network message passing & mean aggregation).",
                "Configured Streamlit Community Cloud deployment and verified online accessibility."
            ]
        },
        {
            "name": "MEYSYA RAHMADIYAH",
            "nim": "021202600016",
            "role": "Mathematical Verification, QA & Documentation",
            "accent": "#D97706",
            "photo": "assetsmeysya.jpg",
            "contributions": [
                "Verified all graph matrix computations (Adjacency, Degree, Incidence, and Laplacian matrices).",
                "Tested Dijkstra's algorithm outputs across custom graphs and Java Island city routes.",
                "Prepared the written report, user guide documentation, and UI quality assurance."
            ]
        },
        {
            "name": "Abdirahman ibrahim",
            "nim": "021202600032",
            "role": "Graph Engine & Java Routing Developer",
            "accent": "#3B82F6",
            "photo": "assetsabdi.jpg",
            "contributions": [
                "Developed Menu 2 (interactive vertex/edge builder, directed/undirected & weighted graph engine).",
                "Constructed the Java Island city-road graph dataset and Dijkstra shortest-path map in Menu 3.",
                "Built responsive dark-themed UI components using Streamlit, NetworkX, Matplotlib, and Folium."
            ]
        }
    ]

    cols = st.columns(3)
    for col, member in zip(cols, team):
        with col:
            render_member_avatar(member)
            contrib_html = "".join(f"<li>{item}</li>" for item in member["contributions"])
            st.markdown(f"""
                <div class="profile-card">
                    <div class="profile-name">{member["name"]}</div>
                    <div class="profile-nim">Student ID: {member["nim"]}</div>
                    <div class="role-badge">{member["role"]}</div>
                    <div style="font-size:12.5px; font-weight:700; color:#F39C6B; margin-bottom:6px;">Project Contributions:</div>
                    <ul class="contrib-list">{contrib_html}</ul>
                </div>
            """, unsafe_allow_html=True)

# =====================================================================
# MENU 2: GRAPH VISUALIZATION
# =====================================================================
elif page == "Menu 2: Graph Visualization":
    st.markdown("""
        <div class="top-banner">
            <span style="font-weight:700; font-size:14px;">📊 Menu 2 • Graph Visualization, Matrices & Dijkstra Shortest Path</span>
            <span class="banner-pill">Directed / Undirected • Weighted / Unweighted • Matrices • Dijkstra</span>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("<h1 style='color:#FFFFFF;'>📊 GRAPH VISUALIZATION & MATRIX ANALYSIS</h1>", unsafe_allow_html=True)
    st.markdown('<div class="orange-divider"></div>', unsafe_allow_html=True)

    col_cfg, col_main = st.columns([1.05, 1.55])

    with col_cfg:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("⚙️ 1. DEFINE GRAPH STRUCTURE")

        g_dir_mode = st.radio(
            "Graph Direction:",
            options=["Undirected", "Directed"],
            horizontal=True
        )
        g_weight_mode = st.radio(
            "Edge Weight Mode:",
            options=["Unweighted", "Weighted"],
            horizontal=True
        )

        is_directed = g_dir_mode == "Directed"
        is_weighted = g_weight_mode == "Weighted"

        vertices_raw = st.text_input(
            "Define Vertices (comma-separated):",
            value="A, B, C, D, E",
            help="Enter vertex labels separated by commas (e.g., A, B, C, D, E)."
        )
        vertices = []
        for item in vertices_raw.split(","):
            v_clean = item.strip()
            if v_clean and v_clean not in vertices:
                vertices.append(v_clean)

        st.markdown("**Define Edges (Add, edit, or delete rows below):**")
        default_edges_df = pd.DataFrame([
            {"Source": "A", "Target": "B", "Weight": 5.0},
            {"Source": "A", "Target": "C", "Weight": 3.0},
            {"Source": "B", "Target": "C", "Weight": 2.0},
            {"Source": "B", "Target": "D", "Weight": 4.0},
            {"Source": "C", "Target": "D", "Weight": 7.0},
            {"Source": "C", "Target": "E", "Weight": 6.0},
            {"Source": "D", "Target": "E", "Weight": 8.0},
        ])

        edited_edges_df = st.data_editor(
            default_edges_df,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Source": st.column_config.TextColumn("Source", required=True),
                "Target": st.column_config.TextColumn("Target", required=True),
                "Weight": st.column_config.NumberColumn(
                    "Weight (≥ 0)",
                    min_value=0.0,
                    step=1.0,
                    default=1.0,
                    disabled=not is_weighted
                ),
            },
            key="menu2_edge_editor"
        )

        valid_edges = []
        invalid_msgs = []
        has_negative_weight = False

        if len(vertices) < 1:
            st.error("Please define at least one vertex.")
        else:
            for idx, row in edited_edges_df.iterrows():
                u = str(row["Source"]).strip() if pd.notna(row["Source"]) else ""
                v = str(row["Target"]).strip() if pd.notna(row["Target"]) else ""
                if not u and not v:
                    continue
                if u not in vertices or v not in vertices:
                    invalid_msgs.append(f"Row {idx + 1}: Edge ({u}, {v}) uses an undefined vertex.")
                    continue
                w_raw = row["Weight"] if (is_weighted and pd.notna(row["Weight"])) else 1.0
                w_val = float(w_raw) if is_weighted else 1.0
                if w_val < 0:
                    has_negative_weight = True
                valid_edges.append((u, v, w_val))

        for msg in invalid_msgs:
            st.warning(msg)

        st.markdown("<hr style='border-color:#26313F;'>", unsafe_allow_html=True)
        st.subheader("🧭 2. DIJKSTRA SHORTEST PATH")
        if len(vertices) >= 2:
            d_col1, d_col2 = st.columns(2)
            with d_col1:
                src_node = st.selectbox("Source Vertex:", vertices, index=0)
            with d_col2:
                dst_node = st.selectbox("Destination Vertex:", vertices, index=len(vertices) - 1)
        else:
            src_node = vertices[0] if vertices else None
            dst_node = None

        st.markdown("</div>", unsafe_allow_html=True)

    G = nx.DiGraph() if is_directed else nx.Graph()
    G.add_nodes_from(vertices)
    for u, v, w in valid_edges:
        G.add_edge(u, v, weight=w)

    shortest_path = []
    shortest_dist = None
    path_edges = set()
    dijkstra_error = None

    if has_negative_weight:
        dijkstra_error = "Dijkstra's algorithm requires nonnegative edge weights (weight ≥ 0)."
    elif src_node and dst_node and src_node in G and dst_node in G:
        try:
            shortest_path = nx.dijkstra_path(G, source=src_node, target=dst_node, weight="weight")
            shortest_dist = nx.dijkstra_path_length(G, source=src_node, target=dst_node, weight="weight")
            for i in range(len(shortest_path) - 1):
                u_p, v_p = shortest_path[i], shortest_path[i + 1]
                path_edges.add((u_p, v_p))
                if not is_directed:
                    path_edges.add((v_p, u_p))
        except nx.NetworkXNoPath:
            dijkstra_error = f"No directed/undirected path exists from **{src_node}** to **{dst_node}**."

    with col_main:
        tab_viz, tab_mat = st.tabs([
            "👁️ GRAPH & DIJKSTRA VISUALIZATION",
            "🔢 GRAPH MATRICES (A, D, M, L)"
        ])

        with tab_viz:
            st.markdown('<div class="panel-card">', unsafe_allow_html=True)
            st.subheader("Interactive Graph & Shortest-Path Highlight")

            if len(vertices) == 0:
                st.info("Add at least one vertex on the left panel to render the graph.")
            else:
                fig, ax = plt.subplots(figsize=(7.4, 4.8))
                fig.patch.set_facecolor("#171E27")
                ax.set_facecolor("#121820")

                pos = nx.spring_layout(G, seed=42)

                node_colors = []
                for node in G.nodes():
                    if node == src_node:
                        node_colors.append("#22C55E")
                    elif node == dst_node:
                        node_colors.append("#EF4444")
                    elif node in shortest_path:
                        node_colors.append("#F59E0B")
                    else:
                        node_colors.append("#3B82F6")

                edge_colors = []
                edge_widths = []
                for u, v in G.edges():
                    if (u, v) in path_edges:
                        edge_colors.append("#E86A2C")
                        edge_widths.append(3.2)
                    else:
                        edge_colors.append("#64748B")
                        edge_widths.append(1.6)

                nx.draw_networkx_nodes(
                    G, pos,
                    node_color=node_colors,
                    node_size=820,
                    edgecolors="#FFFFFF",
                    linewidths=1.6,
                    ax=ax
                )
                nx.draw_networkx_labels(
                    G, pos,
                    font_color="#FFFFFF",
                    font_weight="bold",
                    font_size=11,
                    ax=ax
                )
                nx.draw_networkx_edges(
                    G, pos,
                    edge_color=edge_colors,
                    width=edge_widths,
                    arrows=is_directed,
                    arrowstyle="-|>",
                    arrowsize=18,
                    connectionstyle="arc3,rad=0.06" if is_directed else "arc3,rad=0.0",
                    ax=ax
                )

                if is_weighted and G.number_of_edges() > 0:
                    edge_labels = {
                        (u, v): f"{d['weight']:g}"
                        for u, v, d in G.edges(data=True)
                    }
                    nx.draw_networkx_edge_labels(
                        G, pos,
                        edge_labels=edge_labels,
                        font_color="#F39C6B",
                        font_size=9.5,
                        font_weight="bold",
                        bbox=dict(boxstyle="round,pad=0.2", facecolor="#121820", edgecolor="none", alpha=0.85),
                        ax=ax
                    )

                ax.margins(0.16)
                ax.axis("off")
                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)

                st.markdown("""
                    <div class="legend-row">
                        <b>Legend:</b> &nbsp;
                        🟢 Source Vertex &nbsp;|&nbsp;
                        🔴 Destination Vertex &nbsp;|&nbsp;
                        🟡 Intermediate Path Vertex &nbsp;|&nbsp;
                        🟠 Dijkstra Shortest Path Edge
                    </div>
                """, unsafe_allow_html=True)

            st.markdown("<hr style='border-color:#26313F;'>", unsafe_allow_html=True)
            st.subheader("📏 Dijkstra's Algorithm Output")
            if dijkstra_error:
                st.warning(dijkstra_error)
            elif shortest_path:
                path_str = " → ".join(shortest_path)
                m1, m2 = st.columns([2, 1])
                m1.success(f"**Shortest Path ({src_node} to {dst_node}):** `{path_str}`")
                unit_lbl = " (edge count)" if not is_weighted else ""
                m2.info(f"**Total Distance:** `{shortest_dist:g}`{unit_lbl}")
            st.markdown("</div>", unsafe_allow_html=True)

        with tab_mat:
            st.markdown('<div class="panel-card">', unsafe_allow_html=True)
            st.subheader("Graph Matrix Representations (Undirected, Unweighted)")

            if is_directed or is_weighted:
                st.info(
                    "Per the project specification, the Adjacency (A), Degree (D), Incidence (M), and "
                    "Laplacian (L) matrices below are computed on the underlying **undirected, unweighted** graph."
                )

            if len(vertices) == 0:
                st.warning("Please define at least one vertex to generate the matrices.")
            else:
                df_A, df_D, df_M, df_L = compute_undirected_unweighted_matrices(vertices, valid_edges)

                r1c1, r1c2 = st.columns(2)
                with r1c1:
                    st.markdown("**1. Adjacency Matrix ($A$)**")
                    st.caption("$A_{ij} = 1$ if vertices $v_i$ and $v_j$ are adjacent, $0$ otherwise.")
                    st.dataframe(df_A, use_container_width=True)
                with r1c2:
                    st.markdown("**2. Degree Matrix ($D$)**")
                    st.caption("Diagonal matrix where $D_{ii} = \\deg(v_i)$ and $0$ off-diagonal.")
                    st.dataframe(df_D, use_container_width=True)

                r2c1, r2c2 = st.columns(2)
                with r2c1:
                    st.markdown("**3. Incidence Matrix ($M$)**")
                    st.caption("$M_{ij} = 1$ if vertex $v_i$ is incident to edge $e_j$, $0$ otherwise.")
                    st.dataframe(df_M, use_container_width=True)
                with r2c2:
                    st.markdown("**4. Laplacian Matrix ($L = D - A$)**")
                    st.caption("Difference between the Degree Matrix $D$ and Adjacency Matrix $A$.")
                    st.dataframe(df_L, use_container_width=True)

            st.markdown("</div>", unsafe_allow_html=True)

# =====================================================================
# MENU 3: SHORT DISTANCE BETWEEN TWO CITIES IN JAVA ISLAND
# =====================================================================
elif page == "Menu 3: Java Island Route":
    st.markdown("""
        <div class="top-banner">
            <span style="font-weight:700; font-size:14px;">🗺️ Menu 3 • Shortest Distance Between Two Cities in Java Island</span>
            <span class="banner-pill">Dijkstra's Algorithm • Cities as Vertices • Road Connections as Weighted Edges</span>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("<h1 style='color:#FFFFFF;'>🗺️ JAVA ISLAND SHORTEST ROUTE FINDER (DIJKSTRA)</h1>", unsafe_allow_html=True)
    st.markdown('<div class="orange-divider"></div>', unsafe_allow_html=True)

    G_java = build_java_graph()
    city_names = sorted(list(JAVA_CITIES.keys()))

    col_ctrl, col_map = st.columns([1, 1.5])

    with col_ctrl:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("📍 SELECT ORIGIN & DESTINATION")
        st.caption(
            f"Graph Model: **{G_java.number_of_nodes()} Cities (Vertices)** and "
            f"**{G_java.number_of_edges()} Highway Connections (Weighted Edges in km)**."
        )

        default_origin = city_names.index("Jakarta")
        default_dest = city_names.index("Surabaya")

        origin_city = st.selectbox("🟢 Source City (Start Vertex):", city_names, index=default_origin)
        dest_city = st.selectbox("🔴 Destination City (Target Vertex):", city_names, index=default_dest)

        map_tile_choice = st.selectbox(
            "🗺️ Map Tile Style:",
            options=["OpenStreetMap", "CartoDB positron", "CartoDB dark_matter"],
            index=0
        )

        opt1, opt2 = st.columns(2)
        with opt1:
            show_all_edges = st.checkbox("Show full road graph", value=True)
        with opt2:
            show_dist_badges = st.checkbox("Show km labels on path", value=True)

        if origin_city == dest_city:
            st.warning("Source and destination cities are identical (Total Distance = 0 km).")
            java_path = [origin_city]
            java_total_km = 0
        else:
            java_path = nx.dijkstra_path(G_java, source=origin_city, target=dest_city, weight="weight")
            java_total_km = nx.dijkstra_path_length(G_java, source=origin_city, target=dest_city, weight="weight")

        st.markdown("<hr style='border-color:#26313F;'>", unsafe_allow_html=True)
        st.subheader("📏 DIJKSTRA SHORTEST ROUTE RESULT")

        m1, m2 = st.columns(2)
        m1.metric("Total Shortest Distance", f"{java_total_km} km")
        m2.metric("Cities Traversed", f"{len(java_path)} cities")

        st.success("**Optimal City Sequence:**\n\n" + " → ".join(java_path))

        if len(java_path) > 1:
            segments = []
            cum_dist = 0
            for i in range(len(java_path) - 1):
                u_c, v_c = java_path[i], java_path[i + 1]
                seg_w = G_java[u_c][v_c]["weight"]
                cum_dist += seg_w
                segments.append({
                    "Step": i + 1,
                    "From City": u_c,
                    "To City": v_c,
                    "Road Distance (km)": seg_w,
                    "Cumulative (km)": cum_dist
                })
            st.markdown("**Segment-by-Segment Breakdown:**")
            st.dataframe(pd.DataFrame(segments), hide_index=True, use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with col_map:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("🗺️ JAVA ISLAND GRAPH & SHORTEST PATH MAP")

        if origin_city == dest_city:
            center_lat, center_lon = JAVA_CITIES[origin_city]
            initial_zoom = 10
        else:
            path_lats = [JAVA_CITIES[c][0] for c in java_path]
            path_lons = [JAVA_CITIES[c][1] for c in java_path]
            center_lat = float(np.mean(path_lats))
            center_lon = float(np.mean(path_lons))
            initial_zoom = 7

        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=initial_zoom,
            tiles=map_tile_choice,
            control_scale=True
        )

        if show_all_edges:
            for u, v, d in G_java.edges(data=True):
                c1, c2 = JAVA_CITIES[u], JAVA_CITIES[v]
                folium.PolyLine(
                    [c1, c2],
                    color="#64748B",
                    weight=2.4,
                    opacity=0.65,
                    tooltip=f"Road Edge: {u} ↔ {v} ({d['weight']} km)"
                ).add_to(m)

        path_coords = [JAVA_CITIES[c] for c in java_path]
        if len(path_coords) > 1:
            folium.PolyLine(
                path_coords,
                color="#E86A2C",
                weight=6,
                opacity=0.95,
                tooltip=f"Dijkstra Shortest Path ({java_total_km} km)"
            ).add_to(m)

            if show_dist_badges:
                for i in range(len(java_path) - 1):
                    u_c, v_c = java_path[i], java_path[i + 1]
                    lat1, lon1 = JAVA_CITIES[u_c]
                    lat2, lon2 = JAVA_CITIES[v_c]
                    mid_lat, mid_lon = (lat1 + lat2) / 2.0, (lon1 + lon2) / 2.0
                    seg_km = G_java[u_c][v_c]["weight"]
                    folium.Marker(
                        location=[mid_lat, mid_lon],
                        icon=folium.DivIcon(
                            icon_size=(54, 20),
                            icon_anchor=(27, 10),
                            html=(
                                f'<div style="background:#171E27; color:#FF9A66; border:1px solid #E86A2C; '
                                f'border-radius:6px; font-size:10px; font-weight:700; text-align:center; '
                                f'padding:1px 4px; box-shadow:0 2px 5px rgba(0,0,0,0.4);">'
                                f'{seg_km} km</div>'
                            )
                        )
                    ).add_to(m)

        path_set = set(java_path)
        for cname, (clat, clon) in JAVA_CITIES.items():
            if cname == origin_city:
                folium.CircleMarker(
                    [clat, clon], radius=8.5, color="#FFFFFF", weight=2,
                    fill=True, fill_color="#22C55E", fill_opacity=1.0,
                    popup=f"<b>Source City:</b> {cname}",
                    tooltip=f"Source Vertex: {cname}"
                ).add_to(m)
            elif cname == dest_city:
                folium.CircleMarker(
                    [clat, clon], radius=8.5, color="#FFFFFF", weight=2,
                    fill=True, fill_color="#EF4444", fill_opacity=1.0,
                    popup=f"<b>Destination City:</b> {cname}",
                    tooltip=f"Destination Vertex: {cname}"
                ).add_to(m)
            elif cname in path_set:
                step_num = java_path.index(cname) + 1
                folium.CircleMarker(
                    [clat, clon], radius=6.5, color="#FFFFFF", weight=1.5,
                    fill=True, fill_color="#F59E0B", fill_opacity=0.95,
                    popup=f"<b>Stop #{step_num}:</b> {cname}",
                    tooltip=f"Route Stop #{step_num}: {cname}"
                ).add_to(m)
            else:
                folium.CircleMarker(
                    [clat, clon], radius=4.5, color="#1E293B", weight=1.2,
                    fill=True, fill_color="#475569", fill_opacity=0.85,
                    popup=f"<b>City Vertex:</b> {cname}",
                    tooltip=f"City Vertex: {cname}"
                ).add_to(m)

        if len(path_coords) > 1:
            m.fit_bounds(path_coords, padding=(35, 35))

        map_key = f"java_map_{origin_city}_{dest_city}_{map_tile_choice}_{show_all_edges}_{show_dist_badges}"
        st_folium(
            m,
            height=500,
            use_container_width=True,
            returned_objects=[],
            key=map_key
        )

        st.markdown("""
            <div class="legend-row">
                <b>Map Graph Legend:</b> &nbsp;
                🟢 Source City &nbsp;|&nbsp;
                🔴 Destination City &nbsp;|&nbsp;
                🟡 Intermediate Route City &nbsp;|&nbsp;
                🟠 Dijkstra Shortest Path &nbsp;|&nbsp;
                ⚫ Other Java Cities
            </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

# =====================================================================
# MENU 4: GRAPH NEURAL NETWORK VISUALIZATION
# =====================================================================
elif page == "Menu 4: GNN Visualization":
    st.markdown("""
        <div class="top-banner">
            <span style="font-weight:700; font-size:14px;">🧠 Menu 4 • Introductory Graph Neural Network (GNN) Visualization</span>
            <span class="banner-pill">Message Passing • Mean Neighborhood Aggregation • Layer-by-Layer Features</span>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("<h1 style='color:#FFFFFF;'>🧠 GRAPH NEURAL NETWORK (GNN) VISUALIZATION</h1>", unsafe_allow_html=True)
    st.markdown('<div class="orange-divider"></div>', unsafe_allow_html=True)

    if "gnn_H0" not in st.session_state:
        st.session_state.gnn_H0 = DEFAULT_GNN_FEATURES.copy()

    G_gnn = nx.Graph()
    G_gnn.add_nodes_from(DEFAULT_GNN_NODES)
    G_gnn.add_edges_from(DEFAULT_GNN_EDGES)

    col_ctrl, col_viz = st.columns([1.05, 1.5])

    with col_ctrl:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("⚙️ GNN CONFIGURATION")

        num_features = st.radio(
            "Number of Numerical Features per Node:",
            options=[1, 2, 3],
            index=1,
            horizontal=True,
            help="Select how many numerical features each node holds (1 to 3)."
        )

        agg_mode = st.radio(
            "Neighborhood Aggregation Rule:",
            options=[
                "Mean Aggregation (Node + Neighbors)",
                "Neighbor-Only Mean Aggregation"
            ],
            index=0
        )
        include_self = agg_mode == "Mean Aggregation (Node + Neighbors)"

        target_node = st.selectbox(
            "Select Target Node to Inspect & Edit:",
            options=DEFAULT_GNN_NODES,
            index=1
        )
        target_idx = DEFAULT_GNN_NODES.index(target_node)

        st.markdown(f"**Edit Initial Features $h_{{{target_node}}}^{{(0)}}$ for Target Node `{target_node}`:**")
        feat_cols = st.columns(num_features)
        for f_i in range(num_features):
            with feat_cols[f_i]:
                new_val = st.number_input(
                    f"Feature {f_i + 1}",
                    value=float(st.session_state.gnn_H0[target_idx, f_i]),
                    step=0.1,
                    format="%.2f",
                    key=f"gnn_feat_{target_node}_{f_i}"
                )
                st.session_state.gnn_H0[target_idx, f_i] = new_val

        b1, b2 = st.columns(2)
        with b1:
            if st.button("🎲 Randomize All Features"):
                st.session_state.gnn_H0 = np.round(np.random.uniform(0.1, 1.0, size=(len(DEFAULT_GNN_NODES), 3)), 2)
                st.rerun()
        with b2:
            if st.button("↺ Reset Default Features"):
                st.session_state.gnn_H0 = DEFAULT_GNN_FEATURES.copy()
                st.rerun()

        st.markdown("<hr style='border-color:#26313F;'>", unsafe_allow_html=True)
        active_layer = st.radio(
            "Select Layer to Visualize on Graph:",
            options=[0, 1, 2],
            index=1,
            format_func=lambda l: {
                0: "Layer 0 (Initial Node Features H⁽⁰⁾)",
                1: "Layer 1 (After 1st Message Passing H⁽¹⁾)",
                2: "Layer 2 (After 2nd Message Passing H⁽²⁾)"
            }[l]
        )
        st.markdown("</div>", unsafe_allow_html=True)

    H0_sliced = st.session_state.gnn_H0[:, :num_features]
    layers_history, step_logs = run_mean_gnn(G_gnn, H0_sliced, num_layers=2, include_self=include_self)
    current_H = layers_history[active_layer]
    target_neighbors = list(G_gnn.neighbors(target_node))

    with col_viz:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader(f"🕸️ MESSAGE PASSING GRAPH — LAYER {active_layer}")

        fig_gnn, ax_gnn = plt.subplots(figsize=(7.4, 4.5))
        fig_gnn.patch.set_facecolor("#171E27")
        ax_gnn.set_facecolor("#121820")

        pos_gnn = {
            "v0": (-0.85, 0.45),
            "v1": (-0.25, 0.80),
            "v2": (-0.25, 0.05),
            "v3": (0.35, 0.75),
            "v4": (0.35, 0.10),
            "v5": (0.90, 0.42),
        }

        node_colors = []
        for node in DEFAULT_GNN_NODES:
            if node == target_node:
                node_colors.append("#E86A2C")
            elif node in target_neighbors:
                node_colors.append("#3B82F6")
            else:
                node_colors.append("#334155")

        nx.draw_networkx_edges(
            G_gnn, pos_gnn,
            edge_color="#64748B",
            width=1.8,
            ax=ax_gnn
        )

        mp_edges = [(nbr, target_node) for nbr in target_neighbors]
        if mp_edges:
            nx.draw_networkx_edges(
                nx.DiGraph(mp_edges), pos_gnn,
                edgelist=mp_edges,
                edge_color="#F59E0B",
                width=2.8,
                arrows=True,
                arrowstyle="-|>",
                arrowsize=18,
                connectionstyle="arc3,rad=0.12",
                ax=ax_gnn
            )

        nx.draw_networkx_nodes(
            G_gnn, pos_gnn,
            node_color=node_colors,
            node_size=900,
            edgecolors="#FFFFFF",
            linewidths=1.8,
            ax=ax_gnn
        )
        nx.draw_networkx_labels(
            G_gnn, pos_gnn,
            font_color="#FFFFFF",
            font_weight="bold",
            font_size=11,
            ax=ax_gnn
        )

        for idx, node in enumerate(DEFAULT_GNN_NODES):
            x, y = pos_gnn[node]
            offset_y = 0.16 if y >= 0.4 else -0.18
            ax_gnn.text(
                x, y + offset_y,
                format_vec(current_H[idx]),
                ha="center", va="center",
                fontsize=9, fontweight="bold",
                color="#FF9A66" if node == target_node else "#E6EDF3",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#0F141A", edgecolor="#2D3A4B", alpha=0.92)
            )

        ax_gnn.margins(0.22)
        ax_gnn.axis("off")
        plt.tight_layout()
        st.pyplot(fig_gnn)
        plt.close(fig_gnn)

        st.markdown(f"""
            <div class="legend-row">
                <b>Legend:</b> &nbsp;
                🟠 Target Node (<code>{target_node}</code>) &nbsp;|&nbsp;
                🔵 1-Hop Neighbors ({", ".join(target_neighbors)}) &nbsp;|&nbsp;
                🟡 Incoming Message Passing to <code>{target_node}</code> &nbsp;|&nbsp;
                ⚫ 2-Hop / Other Nodes
            </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # --- STEP-BY-STEP TARGET NODE BREAKDOWN & FULL TABLE ---
    c_step, c_table = st.columns([1.05, 1.35])

    with c_step:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader(f"🔍 STEP-BY-STEP AGGREGATION FOR `{target_node}`")

        l1_info = step_logs[0][target_node]
        l2_info = step_logs[1][target_node]

        terms_l1 = " + ".join(format_vec(vec) for vec in l1_info["neighbor_vectors"].values())
        denom_l1 = len(l1_info["agg_nodes"])
        st.markdown(
            f"**Layer 1 Update ($h_{{{target_node}}}^{{(1)}}$):**\n"
            f"- Aggregated set: `{{{', '.join(l1_info['agg_nodes'])}}}`\n"
            f"- Calculation: $\\frac{{1}}{{{denom_l1}}} \\big({terms_l1}\\big)$\n"
            f"- Result: **`{format_vec(l1_info['result'])}`**"
        )

        st.markdown("<hr style='border-color:#26313F;'>", unsafe_allow_html=True)

        terms_l2 = " + ".join(format_vec(vec) for vec in l2_info["neighbor_vectors"].values())
        denom_l2 = len(l2_info["agg_nodes"])
        st.markdown(
            f"**Layer 2 Update ($h_{{{target_node}}}^{{(2)}}$):**\n"
            f"- Aggregated set (now carrying 2-hop info): `{{{', '.join(l2_info['agg_nodes'])}}}`\n"
            f"- Calculation: $\\frac{{1}}{{{denom_l2}}} \\big({terms_l2}\\big)$\n"
            f"- Result: **`{format_vec(l2_info['result'])}`**"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with c_table:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("📋 NODE FEATURE REPRESENTATIONS ACROSS LAYERS")

        table_rows = []
        for idx, node in enumerate(DEFAULT_GNN_NODES):
            table_rows.append({
                "Node": f"{node} (Target)" if node == target_node else node,
                "Neighbors N(v)": ", ".join(G_gnn.neighbors(node)),
                "Initial H⁽⁰⁾": format_vec(layers_history[0][idx]),
                "Layer 1 H⁽¹⁾": format_vec(layers_history[1][idx]),
                "Layer 2 H⁽²⁾": format_vec(layers_history[2][idx]),
            })
        st.dataframe(pd.DataFrame(table_rows), hide_index=True, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # --- MATHEMATICAL EXPLANATION & ASSUMPTIONS ---
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("📘 AGGREGATION RULE, ASSUMPTIONS & NEIGHBORHOOD INFLUENCE")
    ex1, ex2 = st.columns(2)
    with ex1:
        st.markdown("""
            **1. Mathematical Aggregation Rule**
            - **With Self-Loops (Default):** Each node averages its own feature vector together with its immediate neighbors:
              $$h_v^{(l+1)} = \\frac{1}{|N(v)| + 1} \\left( h_v^{(l)} + \\sum_{u \\in N(v)} h_u^{(l)} \\right)$$
            - **Neighbor-Only Mean:** Each node updates purely from the average of its neighbors $u \\in N(v)$:
              $$h_v^{(l+1)} = \\frac{1}{|N(v)|} \\sum_{u \\in N(v)} h_u^{(l)}$$
        """)
    with ex2:
        st.markdown("""
            **2. Model Assumptions & How Neighbors Influence Nodes**
            - **Assumptions:** The graph is undirected and unweighted; all neighbors contribute equally during mean pooling; no trainable weight matrix $W$ or non-linear activation is applied so pure structural smoothing is isolated.
            - **Neighborhood Influence:** At **Layer 1**, a target node's representation blends information from its direct **1-hop neighbors**. At **Layer 2**, because those neighbors have already aggregated from their own neighbors, **2-hop information** reaches the target node, causing connected nodes' features to gradually smooth toward local neighborhood averages.
        """)
    st.markdown("</div>", unsafe_allow_html=True)

# --- FOOTER ---
st.markdown("""
<div class="footer">
    🌐 GRAPH MATRIX PRO • DISCRETE MATHEMATICS FINAL PROJECT © 2026 | BUILT WITH PYTHON, STREAMLIT, NETWORKX & FOLIUM
</div>
""", unsafe_allow_html=True)
