#!/usr/bin/env python3

import requests
import json
import time
import os
from collections import Counter

facilities = [
    {"team": "Arizona Cardinals", "lat": 33.7576, "lon": -112.2626},
    {"team": "Atlanta Falcons", "lat": 34.1903, "lon": -84.2913},
    {"team": "Baltimore Ravens", "lat": 39.4289, "lon": -76.8062},
    {"team": "Buffalo Bills", "lat": 42.7788, "lon": -78.7369},
    {"team": "Carolina Panthers", "lat": 35.1353, "lon": -80.8524},
    {"team": "Chicago Bears", "lat": 42.1777, "lon": -87.8656},
    {"team": "Cincinnati Bengals", "lat": 39.0974, "lon": -84.5131},
    {"team": "Cleveland Browns", "lat": 41.3671, "lon": -81.9117},
    {"team": "Dallas Cowboys", "lat": 33.1535, "lon": -96.8375},
    {"team": "Denver Broncos", "lat": 39.6548, "lon": -104.8826},
    {"team": "Detroit Lions", "lat": 42.2621, "lon": -83.2124},
    {"team": "Green Bay Packers", "lat": 44.5011, "lon": -88.0626},
    {"team": "Houston Texans", "lat": 29.7597, "lon": -95.1864},
    {"team": "Indianapolis Colts", "lat": 40.0344, "lon": -86.3206},
    {"team": "Jacksonville Jaguars", "lat": 30.3242, "lon": -81.6371},
    {"team": "Kansas City Chiefs", "lat": 39.0489, "lon": -94.4848},
    {"team": "Las Vegas Raiders", "lat": 36.0156, "lon": -114.9782},
    {"team": "Los Angeles Chargers", "lat": 33.9146, "lon": -118.3889},
    {"team": "Los Angeles Rams", "lat": 33.9534, "lon": -118.3395},
    {"team": "Miami Dolphins", "lat": 25.9581, "lon": -80.2389},
    {"team": "Minnesota Vikings", "lat": 44.8176, "lon": -93.2269},
    {"team": "New England Patriots", "lat": 42.0909, "lon": -71.2643},
    {"team": "New Orleans Saints", "lat": 30.1183, "lon": -90.0784},
    {"team": "New York Giants", "lat": 40.8153, "lon": -74.0745},
    {"team": "New York Jets", "lat": 40.7919, "lon": -74.4277},
    {"team": "Philadelphia Eagles", "lat": 39.9012, "lon": -75.1731},
    {"team": "Pittsburgh Steelers", "lat": 40.4459, "lon": -80.0151},
    {"team": "San Francisco 49ers", "lat": 37.3382, "lon": -121.9626},
    {"team": "Seattle Seahawks", "lat": 47.4829, "lon": -122.2171},
    {"team": "Tampa Bay Buccaneers", "lat": 27.9758, "lon": -82.4581},
    {"team": "Tennessee Titans", "lat": 36.1627, "lon": -86.7816},
    {"team": "Washington Commanders", "lat": 39.0438, "lon": -77.4874},
]

overpass_url = "http://overpass-api.de/api/interpreter"

os.makedirs('nfl_screenshots', exist_ok=True)

def query_osm_landuse(lat, lon, radius_m=402):
    query = f"""
    [out:json];
    (
      way["landuse"](around:{radius_m},{lat},{lon});
      relation["landuse"](around:{radius_m},{lat},{lon});
      way["amenity"](around:{radius_m},{lat},{lon});
      way["building"](around:{radius_m},{lat},{lon});
    );
    out center;
    """
    
    try:
        response = requests.post(overpass_url, data=query, timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        return None

def categorize_landuse(landuse_tag, amenity_tag):
    if landuse_tag:
        if landuse_tag in ['residential', 'allotments']:
            return 'Residential'
        elif landuse_tag in ['commercial', 'retail']:
            return 'Commercial'
        elif landuse_tag in ['industrial', 'construction']:
            return 'Industrial'
        elif landuse_tag in ['farmland', 'forest', 'meadow', 'grass', 'heath']:
            return 'Natural/Green'
        elif landuse_tag in ['park', 'recreation_ground', 'village_green']:
            return 'Parks/Recreation'
        elif landuse_tag in ['military', 'quarry', 'landfill']:
            return 'Other Use'
        elif landuse_tag == 'institutional':
            return 'Institutional'
        else:
            return f'Other ({landuse_tag})'
    
    if amenity_tag:
        if amenity_tag in ['hospital', 'clinic', 'doctors']:
            return 'Medical'
        elif amenity_tag in ['school', 'university', 'college']:
            return 'Education'
        elif amenity_tag in ['parking', 'parking_entrance']:
            return 'Parking'
        elif amenity_tag in ['restaurant', 'cafe', 'bar', 'pub']:
            return 'Food/Beverage'
        elif amenity_tag in ['shop', 'supermarket', 'market']:
            return 'Retail'
        elif amenity_tag in ['bank', 'post_office']:
            return 'Services'
        else:
            return f'Amenity ({amenity_tag})'
    
    return 'Unknown'

def get_satellite_map_url(lat, lon, zoom=15, width=500, height=500):
    return f"https://maps.googleapis.com/maps/api/staticmap?center={lat},{lon}&zoom={zoom}&size={width}x{height}&maptype=satellite&key=AIzaSyDummyKeyForDemo"

print("=" * 90)
print("NFL PRACTICE FACILITIES - LAND USE & SATELLITE ANALYSIS")
print("=" * 90)
print("\nQuerying OpenStreetMap for land use data...")
print("Generating satellite map URLs...\n")

results = []

for i, facility in enumerate(facilities):
    print(f"[{i+1:2d}/32] {facility['team']:30}", end=" ... ", flush=True)
    
    osm_data = query_osm_landuse(facility['lat'], facility['lon'], radius_m=402)
    
    if osm_data is None:
        print("QUERY FAILED")
        results.append({
            'team': facility['team'],
            'lat': facility['lat'],
            'lon': facility['lon'],
            'status': 'failed',
            'landuse_breakdown': {},
            'satellite_url': get_satellite_map_url(facility['lat'], facility['lon'])
        })
        time.sleep(2)
        continue
    
    elements = osm_data.get('elements', [])
    
    landuse_categories = []
    
    for element in elements:
        tags = element.get('tags', {})
        landuse = tags.get('landuse')
        amenity = tags.get('amenity')
        building = tags.get('building')
        
        if landuse or amenity or building:
            category = categorize_landuse(landuse, amenity)
            landuse_categories.append(category)
    
    category_counts = Counter(landuse_categories)
    total_features = len(landuse_categories)
    
    category_breakdown = {
        cat: round((count / total_features * 100), 1) if total_features > 0 else 0
        for cat, count in category_counts.items()
    }
    
    if category_counts:
        dominant = category_counts.most_common(1)[0][0]
        print(f"FOUND {total_features} | Dominant: {dominant}")
    else:
        dominant = "None found"
        print(f"No features found")
    
    satellite_url = f"https://maps.googleapis.com/maps/api/staticmap?center={facility['lat']},{facility['lon']}&zoom=15&size=500x500&maptype=satellite"
    
    results.append({
        'team': facility['team'],
        'lat': facility['lat'],
        'lon': facility['lon'],
        'status': 'success',
        'total_features': total_features,
        'dominant_landuse': dominant,
        'landuse_breakdown': dict(category_breakdown),
        'satellite_url': satellite_url
    })
    
    time.sleep(2)

output_file = 'nfl_analysis.json'
with open(output_file, 'w') as f:
    json.dump(results, f, indent=2)

print(f"\nResults saved to: {output_file}")

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NFL Practice Facilities - Land Use Analysis</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 40px 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        .header {
            text-align: center;
            color: white;
            margin-bottom: 50px;
        }
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .header p {
            font-size: 1.1em;
            opacity: 0.9;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(500px, 1fr));
            gap: 30px;
            margin-bottom: 50px;
        }
        .card {
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.4);
        }
        .card-image {
            width: 100%;
            height: 300px;
            background: #f0f0f0;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }
        .card-image img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        .card-image.no-image {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-size: 0.9em;
            text-align: center;
            padding: 20px;
        }
        .card-content {
            padding: 25px;
        }
        .card-title {
            font-size: 1.4em;
            font-weight: bold;
            color: #333;
            margin-bottom: 15px;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
        }
        .card-stat {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #eee;
            font-size: 0.95em;
        }
        .card-stat:last-child {
            border-bottom: none;
        }
        .stat-label {
            font-weight: 600;
            color: #555;
        }
        .stat-value {
            color: #764ba2;
            font-weight: bold;
        }
        .landuse-breakdown {
            margin-top: 15px;
            padding-top: 15px;
            border-top: 2px solid #eee;
        }
        .landuse-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
            font-size: 0.9em;
        }
        .landuse-label {
            color: #555;
        }
        .landuse-bar {
            flex: 1;
            height: 20px;
            background: #f0f0f0;
            border-radius: 10px;
            margin: 0 10px;
            overflow: hidden;
        }
        .landuse-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 0.75em;
            font-weight: bold;
        }
        .landuse-percent {
            color: #764ba2;
            font-weight: bold;
            min-width: 40px;
            text-align: right;
        }
        .map-link {
            display: inline-block;
            margin-top: 15px;
            padding: 10px 15px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 6px;
            font-size: 0.9em;
            transition: background 0.3s;
        }
        .map-link:hover {
            background: #764ba2;
        }
        .coordinates {
            font-size: 0.85em;
            color: #999;
            margin-top: 10px;
            font-family: monospace;
        }
        .failed {
            background: #fff3cd;
        }
        .failed .card-title {
            color: #856404;
            border-color: #ffc107;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏈 NFL Practice Facilities Analysis</h1>
            <p>Land Use Classification & Satellite Imagery - 0.25 Mile Radius Buffer</p>
        </div>
        
        <div class="grid">
"""

for result in results:
    team_class = 'failed' if result['status'] == 'failed' else ''
    
    satellite_img = ''
    if result['status'] == 'success':
        satellite_img = f'<img src="{result["satellite_url"]}&key=AIzaSyDummyKeyForDemo" alt="Satellite map">'
    else:
        satellite_img = '<div class="no-image">Query failed - check coordinates</div>'
    
    html_content += f"""
            <div class="card {team_class}">
                <div class="card-image">
                    {satellite_img}
                </div>
                <div class="card-content">
                    <div class="card-title">{result['team']}</div>
                    <div class="card-stat">
                        <span class="stat-label">Total Features</span>
                        <span class="stat-value">{result.get('total_features', 'N/A')}</span>
                    </div>
                    <div class="card-stat">
                        <span class="stat-label">Dominant Land Use</span>
                        <span class="stat-value">{result.get('dominant_landuse', 'N/A')}</span>
                    </div>
"""
    
    if result['status'] == 'success' and result.get('landuse_breakdown'):
        html_content += '<div class="landuse-breakdown"><strong>Land Use Breakdown:</strong>'
        for landuse, percent in sorted(result['landuse_breakdown'].items(), key=lambda x: x[1], reverse=True)[:5]:
            html_content += f"""
                    <div class="landuse-item">
                        <span class="landuse-label">{landuse}</span>
                        <div class="landuse-bar">
                            <div class="landuse-fill" style="width: {percent}%">{percent}%</div>
                        </div>
                        <span class="landuse-percent">{percent}%</span>
                    </div>
"""
        html_content += '</div>'
    
    html_content += f"""
                    <div class="coordinates">
                        📍 {result['lat']:.4f}, {result['lon']:.4f}
                    </div>
                    <a href="https://www.google.com/maps/@{result['lat']},{result['lon']},15z" target="_blank" class="map-link">View on Google Maps</a>
                </div>
            </div>
"""

html_content += """
        </div>
    </div>
</body>
</html>
"""

html_file = 'nfl_facilities_visualization.html'
with open(html_file, 'w') as f:
    f.write(html_content)

print(f"HTML visualization saved to: {html_file}")
print("\nOpen nfl_facilities_visualization.html in your browser to view the analysis!")
print("\nNote: You'll need a Google Maps API key for satellite images.")
print("Replace 'AIzaSyDummyKeyForDemo' with your actual API key in the HTML file.")