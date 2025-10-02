import streamlit as st
import numpy as np
import folium
from streamlit_folium import st_folium
import requests

# ----------------------------
# Functions
# ----------------------------
def impact_energy(diameter_m, velocity_ms, density=3000):
    radius = diameter_m / 2
    volume = (4/3) * np.pi * radius**3
    mass = volume * density
    return 0.5 * mass * velocity_ms**2

def blast_radius(energy_joules):
    return (energy_joules ** (1/3)) / 1e5

# ----------------------------
# Page Config
# ----------------------------
st.set_page_config(page_title="MeteorShield Sarawak", layout="wide")

# ----------------------------
# Sidebar Navigation
# ----------------------------
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Main Page", "Impact Simulation"])

# ----------------------------
# Main Page
# ----------------------------
if page == "Main Page":
    st.markdown(
        "<h1 style='text-align: center;'>🌍 MeteorShield Sarawak</h1>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align: center; font-size:18px;'>Welcome to MeteorShield Sarawak.<br>"
        "This tool helps visualize the potential impact of asteroid collisions in Sarawak.<br>"
        "Navigate to the simulation page using the sidebar to get started.</p>",
        unsafe_allow_html=True
    )

# ----------------------------
# Impact Simulation Page
# ----------------------------
elif page == "Impact Simulation":
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Asteroid Input (NASA Data)")

        # --- Fetch NASA NEO Data ---
        NASA_API_KEY = "1S5SkfwAUwYV66lmLn5ht3DHUNQT05yXhxtIUPPe"  # replace with your real key from https://api.nasa.gov/
        url = f"https://api.nasa.gov/neo/rest/v1/neo/browse?api_key={NASA_API_KEY}"
        response = requests.get(url).json()

        asteroids = response.get("near_earth_objects", [])
        asteroid_names = [a["name"] for a in asteroids]

        # Dropdown to choose asteroid
        selected = st.selectbox("Choose Asteroid", asteroid_names)

        # Extract diameter + velocity
        asteroid_data = next(a for a in asteroids if a["name"] == selected)
        diameter = asteroid_data["estimated_diameter"]["meters"]["estimated_diameter_max"]
        velocity = float(asteroid_data["close_approach_data"][0]["relative_velocity"]["kilometers_per_second"]) * 1000  # convert to m/s

        # City dropdown
        locations = {
            "Kuching": [1.55, 110.33],
            "Sibu": [2.29, 111.83],
            "Miri": [4.40, 113.99],
            "Bintulu": [3.17, 113.03]
        }
        city = st.selectbox("Impact Location", list(locations.keys()))
        lat, lon = locations[city]

        # Calculations
        energy = impact_energy(diameter, velocity)
        radius = blast_radius(energy)

        st.subheader("Impact Results")
        r1, r2 = st.columns(2)
        r1.metric("Energy (J)", f"{energy:.2e}")
        r2.metric("Radius (km)", f"{radius:.1f}")

    with col2:
        st.subheader("Impact Zone")
        adjusted_lon = lon - 2.0
        m = folium.Map(location=[lat, adjusted_lon], zoom_start=6)

        folium.Marker([lat, lon], popup=f"Impact at {city}", tooltip=city).add_to(m)
        folium.Circle(
            location=[lat, lon],
            radius=radius*1000,
            popup=f"Blast Zone ~ {radius:.1f} km",
            color="red",
            fill=True
        ).add_to(m)

        st_folium(m, width=700, height=400)
