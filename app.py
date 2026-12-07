import base64
import os
import urllib.parse
import folium
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import requests
import streamlit as st
from streamlit_folium import st_folium

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Graph Matrix Pro",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)


def make_avatar_data_uri(name: str, accent: str = "#E86A2C") -> str:
    """Membuat avatar SVG bertema gelap dan aksen hangat jika foto belum tersedia."""
    parts = [p[0].upper() for p in name.strip().split() if p]
    initials = "".join(parts[:2]) or "GM"
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="220" height="250" viewBox="0 0 220 250">
        <defs>
            <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#141C24"/>
                <stop offset="100%" stop-color="#22303F"/>
            </linearGradient>
        </defs>
        <rect width="220" height="250" rx="18" fill="url(#bg)"/>
        <circle cx="110" cy="96" r="44" fill="{accent}" opacity="0.92"/>
        <text x="110" y="110" text-anchor="middle" fill="#FFFFFF" font-family="Arial, sans-serif" font-size="34" font-weight="bold">{initials}</text>
        <rect x="34" y="162" width="152" height="6" rx="3" fill="{accent}" opacity="0.75"/>
        <text x="110" y="192" text-anchor="middle" fill="#F3F6F9" font-family="Arial, sans-serif" font-size="14" font-weight="bold">{urllib.parse.quote(name.split()[0])}</text>
        <text x="110" y="213" text-anchor="middle" fill="#9AA7B4" font-family="Arial, sans-serif" font-size="11">Graph Matrix Pro</text>
    </svg>
    """.strip()
    encoded = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return f"data:image/svg+xml;base64,{encoded}"


def get_member_image(member: dict):
    """Mengembalikan path file foto lokal jika ada, atau fallback ke avatar SVG."""
    photo_path = member.get("photo")
    if photo_path and os.path.isfile(photo_path):
        return photo_path
    return make_avatar_data_uri(member["name"], member.get("accent", "#E86A2C"))


# --- CUSTOM CSS (Tema Hitam / Dark Slate & Terracotta Amber) ---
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
        font-size: 19px;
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
    .orange-banner {
        background: linear-gradient(120deg, #16202A 0%, #243342 52%, #E86A2C 100%);
        padding: 14px 22px;
        border-radius: 14px;
        margin-bottom: 22px;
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
        margin-top: -8px;
        margin-bottom: 18px;
    }
    .top-pill-card {
        background-color: #171E27;
        height: 14px;
        border-radius: 999px;
        border-left: 10px solid #E86A2C;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.25);
        margin-bottom: 16px;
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
        padding: 22px 20px;
        border-radius: 16px;
        border: 1px solid #26313F;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28);
        text-align: center;
        margin-top: 10px;
    }
    .profile-name {
        font-size: 18px;
        font-weight: 800;
        margin: 6px 0 4px 0;
        color: #FFFFFF;
    }
    .profile-nim {
        font-size: 13px;
        font-weight: 700;
        color: #9AA7B4;
        margin-bottom: 10px;
    }
    .role-badge {
        background-color: rgba(232, 106, 44, 0.16);
        color: #FF9A66;
        border: 1px solid rgba(232, 106, 44, 0.45);
        padding: 7px 14px;
        border-radius: 18px;
        font-size: 12px;
        font-weight: 700;
        display: inline-block;
        margin: 6px 0 6px 0;
    }
    .overview-card {
        background-color: #171E27;
        padding: 22px 24px;
        border-radius: 16px;
        border: 1px solid #26313F;
        border-top: 4px solid #E86A2C;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.28);
        height: 100%;
    }
    .overview-card ul {
        padding-left: 18px;
        margin-top: 10px;
        font-size: 14px;
        color: #DCE3EA;
    }
    .overview-card li {
