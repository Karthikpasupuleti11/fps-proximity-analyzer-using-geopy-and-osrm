import streamlit as st
import pandas as pd
from geopy.distance import geodesic
import folium
from streamlit_folium import st_folium
import requests
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# ---------- Page Configuration ----------
st.set_page_config(
    page_title="FPS Shop Finder",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Streamlit-Optimized Custom CSS ----------
st.markdown("""
    <style>
    .hero-header {
        background: #1f2937;
        color: white;
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 1.5rem;
        border: 1px solid #374151;
    }
    
    .hero-title {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .hero-subtitle {
        font-size: 1.1rem;
        opacity: 0.9;
        font-weight: 400;
    }
    
    .metric-card {
        background: #f9fafb;
        color: #111827;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        margin-bottom: 1rem;
        text-align: center;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0.5rem;
    }
    
    .metric-label {
        font-size: 0.875rem;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 500;
    }
    
    .info-card {
        background: #f9fafb;
        color: #111827;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 4px solid #1f2937;
        margin: 1rem 0;
        border: 1px solid #e5e7eb;
    }
    
    .distance-range-card {
        background: #f9fafb;
        color: #111827;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border: 1px solid #e5e7eb;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    
    .range-emoji {
        font-size: 1.2rem;
        margin-right: 1rem;
    }
    
    .range-text {
        font-weight: 600;
        color: #374151;
    }
    
    .range-count {
        background: #1f2937;
        color: white;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.875rem;
    }
    
    .stButton > button {
        background: #1f2937;
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 6px;
        font-weight: 600;
        width: 100%;
    }
    
    .stButton > button:hover {
        background: #374151;
    }
    
    .map-container {
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #e5e7eb;
        margin-bottom: 1rem;
    }
    
    .success-message {
        background: #f0fdf4;
        color: #166534;
        padding: 1rem;
        border-radius: 6px;
        border-left: 4px solid #22c55e;
        margin: 1rem 0;
    }
    
    .warning-message {
        background: #fefce8;
        color: #a16207;
        padding: 1rem;
        border-radius: 6px;
        border-left: 4px solid #eab308;
        margin: 1rem 0;
    }
    
    .welcome-container {
        background: #f9fafb;
        color: #111827;
        padding: 3rem 2rem;
        border-radius: 10px;
        text-align: center;
        margin: 2rem 0;
        border: 1px solid #e5e7eb;
    }
    
    .feature-card {
        background: #f9fafb;
        color: #111827;
        padding: 1.5rem;
        border-radius: 8px;
        text-align: center;
        border: 1px solid #e5e7eb;
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# ---------- Hero Header ----------
st.markdown("""
    <div class="hero-header">
        <div class="hero-title">🏪 FPS Shop Finder</div>
        <div class="hero-subtitle">Intelligent Distance Analysis & Route Planning System</div>
    </div>
""", unsafe_allow_html=True)

# ---------- OSRM Route Function ----------
def get_osrm_route_polyline(source, destination):
    try:
        url = f"http://router.project-osrm.org/route/v1/driving/{source[1]},{source[0]};{destination[1]},{destination[0]}?overview=full&geometries=geojson"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if data.get("routes"):
                route = data["routes"][0]
                distance_km = route["distance"] / 1000
                coords = route["geometry"]["coordinates"]
                route_polyline = [(lat, lon) for lon, lat in coords]
                return distance_km, route_polyline
    except:
        pass
    return None, []

# ---------- Enhanced PDF Report Generator ----------
def generate_pdf_report(school_name, school_id, range_counts, total_fps, output_path):
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4

    # Header
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, 800, "FPS Distance Distribution Report")
    
    # School details box
    c.setStrokeColorRGB(0.4, 0.49, 0.92)
    c.setFillColorRGB(0.95, 0.96, 1)
    c.rect(50, 720, 500, 60, fill=1)
    
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(60, 760, f"School: {school_name}")
    c.setFont("Helvetica", 12)
    c.drawString(60, 740, f"School ID: {school_id} | Total FPS Shops: {total_fps}")
    c.drawString(60, 725, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Distance summary
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 680, "Distance Range Distribution")

    y = 650
    colors = [(0.13, 0.7, 0.67), (1, 0.76, 0), (1, 0.6, 0), (0.86, 0.2, 0.27)]
    ranges = ["<1", "1-2", "2-5", ">5"]
    
    for i, label in enumerate(ranges):
        count = range_counts.get(label, 0)
        
        # Draw colored circle
        c.setFillColorRGB(*colors[i])
        c.circle(70, y, 8, fill=1)
        
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica", 12)
        c.drawString(90, y-5, f"{label} km: {count} FPS shops")
        y -= 30

    c.showPage()
    c.save()

# ---------- Enhanced Sidebar ----------
with st.sidebar:
    st.markdown("### 📤 Data Upload Center")
    
    uploaded_file = st.file_uploader(
        "Choose file", 
        type=["xlsx", "csv"],
        help="Upload your school and FPS shop data file"
    )
    
    if uploaded_file:
        st.markdown("""
            <div class="success-message">
                ✅ File uploaded successfully!
            </div>
        """, unsafe_allow_html=True)

# ---------- Main Content ----------
if uploaded_file:
    try:
        # Load data
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        # Data preview section
        with st.expander("📄 Data Preview & Statistics", expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{len(df)}</div>
                        <div class="metric-label">Total Records</div>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                unique_schools = df['school_id'].nunique() if 'school_id' in df.columns else 0
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{unique_schools}</div>
                        <div class="metric-label">Unique Schools</div>
                    </div>
                """, unsafe_allow_html=True)
            
            with col3:
                unique_fps = df['MLS code'].nunique() if 'MLS code' in df.columns else 0
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{unique_fps}</div>
                        <div class="metric-label">FPS Shops</div>
                    </div>
                """, unsafe_allow_html=True)
            
            st.dataframe(df.head(10), use_container_width=True)

        # Clean data
        df_clean = df.dropna(subset=["School Lattitude", "School Longitude", "FPS Lattitude", "FPS Logitude"])
        
        if len(df_clean) == 0:
            st.markdown("""
                <div class="warning-message">
                    ⚠ No valid coordinate data found. Please check your file format.
                </div>
            """, unsafe_allow_html=True)
        else:
            # School selection
            schools = df_clean[["school_id", "name_of_the_school", "School Lattitude", "School Longitude"]].drop_duplicates()
            schools["label"] = schools["name_of_the_school"] + " (ID: " + schools["school_id"].astype(str) + ")"

            st.markdown("### 🏫 School Selection")
            school_option = st.selectbox(
                "Choose a school to analyze", 
                schools["label"],
                help="Select a school to find the nearest FPS shops and analyze distances"
            )

            if school_option:
                selected_row = schools[schools["label"] == school_option].iloc[0]
                school_coord = (selected_row["School Lattitude"], selected_row["School Longitude"])
                school_name = selected_row["name_of_the_school"]
                school_id = selected_row["school_id"]

                # Calculate distances
                fps_shops = df_clean[["MLS name", "MLS code", "shop_no", "status", "FPS Lattitude", "FPS Logitude"]].copy()

                def compute_distance(row):
                    shop_coord = (row["FPS Lattitude"], row["FPS Logitude"])
                    return geodesic(school_coord, shop_coord).km

                fps_shops["distance_km"] = fps_shops.apply(compute_distance, axis=1)

                # Find nearest shop
                nearest_shop = fps_shops.loc[fps_shops["distance_km"].idxmin()]
                nearest_coord = (nearest_shop["FPS Lattitude"], nearest_shop["FPS Logitude"])
                shop_code = nearest_shop["MLS code"]
                shop_name = nearest_shop["MLS name"]

                # Get route
                route_distance, route_polyline = get_osrm_route_polyline(school_coord, nearest_coord)

                # School and shop details
                st.markdown("---")
                st.markdown("### 🎯 Analysis Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"""
                        <div class="info-card">
                            <h4>🏫 Selected School</h4>
                            <p><strong>Name:</strong> {school_name}</p>
                            <p><strong>ID:</strong> {school_id}</p>
                            <p><strong>Coordinates:</strong> {school_coord[0]:.6f}, {school_coord[1]:.6f}</p>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                        <div class="info-card">
                            <h4>🏪 Nearest FPS Shop</h4>
                            <p><strong>Name:</strong> {shop_name}</p>
                            <p><strong>Code:</strong> {shop_code}</p>
                            <p><strong>Status:</strong> {nearest_shop['status']}</p>
                        </div>
                    """, unsafe_allow_html=True)

                # Distance metrics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-value">{nearest_shop['distance_km']:.2f}</div>
                            <div class="metric-label">📏 Straight Distance (km)</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    route_text = f"{route_distance:.2f}" if route_distance else "N/A"
                    st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-value">{route_text}</div>
                            <div class="metric-label">🛣 Route Distance (km)</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    if route_distance:
                        time_estimate = (route_distance / 40) * 60  # Assuming 40 km/h average speed
                        st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-value">{time_estimate:.0f}</div>
                                <div class="metric-label">⏱ Est. Time (min)</div>
                            </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-value">N/A</div>
                                <div class="metric-label">⏱ Est. Time (min)</div>
                            </div>
                        """, unsafe_allow_html=True)

                # Interactive Map
                st.markdown("### 🗺 Interactive Map")
                
                m = folium.Map(location=school_coord, zoom_start=13)
                
                # School marker
                folium.Marker(
                    location=school_coord,
                    popup=folium.Popup(f"""
                        <div style='font-family: Arial; min-width: 200px;'>
                            <h4 style='color: #2563eb; margin-bottom: 10px;'>🏫 {school_name}</h4>
                            <p><strong>ID:</strong> {school_id}</p>
                            <p><strong>Coordinates:</strong><br>{school_coord[0]:.6f}, {school_coord[1]:.6f}</p>
                        </div>
                    """, max_width=300),
                    icon=folium.Icon(color="blue", icon="graduation-cap", prefix="fa")
                ).add_to(m)

                # FPS shop marker
                folium.Marker(
                    location=nearest_coord,
                    popup=folium.Popup(f"""
                        <div style='font-family: Arial; min-width: 200px;'>
                            <h4 style='color: #16a34a; margin-bottom: 10px;'>🏪 {shop_name}</h4>
                            <p><strong>Code:</strong> {shop_code}</p>
                            <p><strong>Status:</strong> {nearest_shop['status']}</p>
                            <p><strong>Distance:</strong> {nearest_shop['distance_km']:.2f} km</p>
                        </div>
                    """, max_width=300),
                    icon=folium.Icon(color="green", icon="shopping-cart", prefix="fa")
                ).add_to(m)

                # Straight line
                folium.PolyLine(
                    locations=[school_coord, nearest_coord],
                    color="red",
                    weight=3,
                    opacity=0.8,
                    popup="Direct Distance"
                ).add_to(m)

                # Route polyline
                if route_polyline:
                    folium.PolyLine(
                        locations=route_polyline,
                        color="blue",
                        weight=4,
                        opacity=0.9,
                        popup=f"Route Distance: {route_distance:.2f} km"
                    ).add_to(m)

                # Display map
                st.markdown('<div class="map-container">', unsafe_allow_html=True)
                st_folium(m, width=None, height=500, returned_objects=["last_object_clicked"])
                st.markdown('</div>', unsafe_allow_html=True)

                # Distance analysis
                def classify_distance(dist):
                    if dist < 1:
                        return "<1"
                    elif 1 <= dist <= 2:
                        return "1-2"
                    elif 2 < dist <= 5:
                        return "2-5"
                    else:
                        return ">5"

                fps_shops["distance_range"] = fps_shops["distance_km"].apply(classify_distance)
                range_counts = fps_shops["distance_range"].value_counts().to_dict()

                # Distance distribution
                st.markdown("### 📊 Distance Distribution Analysis")
                
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    # Distance range cards
                    ranges_data = [
                        ("<1", "🟢", "#10b981"),
                        ("1-2", "🟡", "#f59e0b"), 
                        ("2-5", "🟠", "#f97316"),
                        (">5", "🔴", "#ef4444")
                    ]
                    
                    for label, emoji, color in ranges_data:
                        count = range_counts.get(label, 0)
                        st.markdown(f"""
                            <div class="distance-range-card">
                                <div>
                                    <span class="range-emoji">{emoji}</span>
                                    <span class="range-text">{label} km range</span>
                                </div>
                                <div class="range-count">{count} shops</div>
                            </div>
                        """, unsafe_allow_html=True)
                
                with col2:
                    # Create pie chart
                    if any(range_counts.values()):
                        fig = px.pie(
                            values=list(range_counts.values()),
                            names=list(range_counts.keys()),
                            title="FPS Shops by Distance Range",
                            color_discrete_sequence=["#10b981", "#f59e0b", "#f97316", "#ef4444"]
                        )
                        fig.update_layout(
                            font=dict(family="Inter, sans-serif"),
                            title_font_size=16,
                            title_x=0.5
                        )
                        st.plotly_chart(fig, use_container_width=True)

                # Detailed FPS shops table
                with st.expander("📋 Detailed FPS Shops Analysis", expanded=False):
                    fps_display = fps_shops.copy()
                    fps_display["distance_km"] = fps_display["distance_km"].round(2)
                    fps_display = fps_display.sort_values("distance_km")
                    
                    st.dataframe(
                        fps_display,
                        use_container_width=True,
                        column_config={
                            "distance_km": st.column_config.NumberColumn(
                                "Distance (km)",
                                help="Straight-line distance from school to FPS shop",
                                format="%.2f"
                            ),
                            "distance_range": st.column_config.TextColumn(
                                "Range",
                                help="Distance range category"
                            )
                        }
                    )

                # PDF Report Generation
                st.markdown("---")
                st.markdown("### 📄 Generate Report")
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown("""
                        <div class="info-card">
                            <h4>📄 PDF Report</h4>
                            <p>Generate a comprehensive PDF report containing all analysis results, 
                            distance distributions, and key metrics for this school.</p>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    if st.button("🚀 Generate PDF Report", use_container_width=True):
                        with st.spinner("Generating PDF report..."):
                            pdf_path = f"{school_id}_fps_report.pdf"
                            generate_pdf_report(school_name, school_id, range_counts, len(fps_shops), pdf_path)
                            
                            with open(pdf_path, "rb") as f:
                                st.download_button(
                                    "⬇ Download PDF Report",
                                    data=f,
                                    file_name=pdf_path,
                                    mime="application/pdf",
                                    use_container_width=True
                                )
                            
                            st.success("✅ PDF report generated successfully!")

    except Exception as e:
        st.markdown(f"""
            <div class="warning-message">
                ❌ Error processing file: {str(e)}<br>
                Please check your file format and ensure all required columns are present.
            </div>
        """, unsafe_allow_html=True)

else:
    # Welcome screen
    st.markdown("""
        <div class="welcome-container">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📍</div>
            <h2 style="color: #111827; margin-bottom: 1rem;">Welcome to FPS Shop Finder</h2>
            <p style="font-size: 1.1rem; color: #6b7280; max-width: 600px; margin: 0 auto;">
                Upload your school and FPS shop data to begin analyzing distances, 
                finding optimal routes, and generating comprehensive reports.
            </p>
            <div style="margin-top: 2rem;">
                <p style="color: #9ca3af;">👈 Start by uploading your data file in the sidebar</p>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Feature highlights
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
            <div class="feature-card">
                <div style="font-size: 2rem; margin-bottom: 1rem;">🗺</div>
                <h4>Interactive Mapping</h4>
                <p style="color: #6b7280; font-size: 0.9rem;">
                    Visualize schools and FPS shops on interactive maps with route planning
                </p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div class="feature-card">
                <div style="font-size: 2rem; margin-bottom: 1rem;">📊</div>
                <h4>Distance Analysis</h4>
                <p style="color: #6b7280; font-size: 0.9rem;">
                    Comprehensive distance distribution analysis with visual charts
                </p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div class="feature-card">
                <div style="font-size: 2rem; margin-bottom: 1rem;">📄</div>
                <h4>PDF Reports</h4>
                <p style="color: #6b7280; font-size: 0.9rem;">
                    Generate professional PDF reports with all analysis results
                </p>
            </div>
        """, unsafe_allow_html=True)