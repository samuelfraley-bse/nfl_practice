#!/usr/bin/env python3

import requests
from PIL import Image, ImageDraw
from io import BytesIO
import math
import os

successful_results = [
    {"team": "Baltimore Ravens", "lat": 39.4289, "lon": -76.8062, "features": 232, "dominant": "Unknown"},
    {"team": "Buffalo Bills", "lat": 42.7788, "lon": -78.7369, "features": 2, "dominant": "Natural/Green"},
    {"team": "Chicago Bears", "lat": 42.1777, "lon": -87.8656, "features": 13, "dominant": "Residential"},
    {"team": "Detroit Lions", "lat": 42.2621, "lon": -83.2124, "features": 232, "dominant": "Unknown"},
    {"team": "Green Bay Packers", "lat": 44.5011, "lon": -88.0626, "features": 164, "dominant": "Unknown"},
    {"team": "Houston Texans", "lat": 29.7597, "lon": -95.1864, "features": 7, "dominant": "Unknown"},
    {"team": "Jacksonville Jaguars", "lat": 30.3242, "lon": -81.6371, "features": 63, "dominant": "Unknown"},
    {"team": "Las Vegas Raiders", "lat": 36.0156, "lon": -114.9782, "features": 83, "dominant": "Unknown"},
    {"team": "Miami Dolphins", "lat": 25.9581, "lon": -80.2389, "features": 78, "dominant": "Natural/Green"},
    {"team": "New England Patriots", "lat": 42.0909, "lon": -71.2643, "features": 62, "dominant": "Unknown"},
    {"team": "Carolina Panthers", "lat": 35.1353, "lon": -80.8524, "features": 189, "dominant": "Unknown"},
]

os.makedirs('nfl_satellite_images', exist_ok=True)

def lat_lon_to_tile(lat, lon, zoom):
    """Convert lat/lon to tile coordinates"""
    n = 2.0 ** zoom
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.log(math.tan(math.radians(lat)) + 1.0 / math.cos(math.radians(lat))) / math.pi) / 2.0 * n)
    return x, y

def download_satellite_tiles(lat, lon, zoom=15, tile_count=2):
    """Download satellite tiles from Esri and create composite image"""
    print(f"    Downloading tiles...", end=" ", flush=True)
    
    try:
        tile_size = 256
        x_center, y_center = lat_lon_to_tile(lat, lon, zoom)
        
        # Create composite image
        composite = Image.new('RGB', (tile_size * tile_count, tile_size * tile_count))
        
        offset = tile_count // 2
        
        for i in range(tile_count):
            for j in range(tile_count):
                tile_x = x_center - offset + i
                tile_y = y_center - offset + j
                
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{tile_y}/{tile_x}"
                
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    tile = Image.open(BytesIO(response.content)).convert('RGB')
                    composite.paste(tile, (i * tile_size, j * tile_size))
        
        print("OK")
        return composite
    except Exception as e:
        print(f"FAILED ({e})")
        return None

def create_placeholder(team_name):
    """Create placeholder image"""
    img = Image.new('RGB', (512, 512), color=(102, 126, 234))
    draw = ImageDraw.Draw(img)
    draw.text((50, 240), f"{team_name}", fill='white')
    draw.text((50, 280), "Satellite image", fill='white')
    draw.text((50, 300), "not available", fill='white')
    return img

print("=" * 70)
print("NFL PRACTICE FACILITIES - SATELLITE IMAGERY DOWNLOAD")
print("=" * 70)
print("\nDownloading satellite tiles from Esri/ArcGIS...")
print("-" * 70)

image_files = {}
success_count = 0

for i, result in enumerate(successful_results):
    team = result['team']
    lat = result['lat']
    lon = result['lon']
    
    print(f"[{i+1:2d}/{len(successful_results)}] {team:30}", end=" ")
    
    img = download_satellite_tiles(lat, lon, zoom=15, tile_count=2)
    
    if img:
        filename = f"nfl_satellite_images/{team.replace(' ', '_').replace('/', '_')}.png"
        img.save(filename)
        image_files[team] = filename
        success_count += 1
    else:
        print("Using placeholder")
        img = create_placeholder(team)
        filename = f"nfl_satellite_images/{team.replace(' ', '_').replace('/', '_')}_placeholder.png"
        img.save(filename)
        image_files[team] = filename

print("-" * 70)
print(f"Downloaded {success_count}/{len(successful_results)} satellite images\n")

print("Generating HTML visualization...")

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NFL Practice Facilities - Satellite Analysis</title>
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
            grid-template-columns: repeat(auto-fill, minmax(480px, 1fr));
            gap: 25px;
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
            height: 350px;
            background: #f0f0f0;
            overflow: hidden;
        }
        .card-image img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        .card-content {
            padding: 20px;
        }
        .card-title {
            font-size: 1.3em;
            font-weight: bold;
            color: #333;
            margin-bottom: 15px;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
        }
        .stat-row {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            font-size: 0.95em;
            border-bottom: 1px solid #eee;
        }
        .stat-row:last-child {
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
        .coordinates {
            font-size: 0.85em;
            color: #999;
            margin-top: 12px;
            font-family: monospace;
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
        .satellite-note {
            font-size: 0.8em;
            color: #999;
            margin-top: 10px;
            font-style: italic;
        }
        .summary-table {
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            margin-top: 40px;
        }
        .summary-table h2 {
            background: #667eea;
            color: white;
            padding: 20px;
            margin: 0;
            font-size: 1.5em;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th {
            background: #f5f5f5;
            padding: 15px;
            text-align: left;
            font-weight: 600;
            color: #333;
            border-bottom: 2px solid #ddd;
        }
        td {
            padding: 12px 15px;
            border-bottom: 1px solid #eee;
        }
        tr:hover {
            background: #f9f9f9;
        }
        tr:last-child td {
            border-bottom: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>NFL Practice Facilities - Satellite Analysis</h1>
            <p>OpenStreetMap Land Use Data + Satellite Imagery - 0.25 Mile Radius</p>
        </div>
        
        <div class="grid">
"""

for result in successful_results:
    team = result['team']
    image_path = image_files.get(team, '')
    
    html_content += f"""
            <div class="card">
                <div class="card-image">
                    <img src="{image_path}" alt="Satellite view of {team}">
                </div>
                <div class="card-content">
                    <div class="card-title">{team}</div>
                    <div class="stat-row">
                        <span class="stat-label">Features Found</span>
                        <span class="stat-value">{result['features']}</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Dominant Land Use</span>
                        <span class="stat-value">{result['dominant']}</span>
                    </div>
                    <div class="coordinates">
                        Lat: {result['lat']:.6f}, Lon: {result['lon']:.6f}
                    </div>
                    <a href="https://www.google.com/maps/@{result['lat']},{result['lon']},500m/data=!3m1!1e3" target="_blank" class="map-link">
                        Open in Google Maps
                    </a>
                    <p class="satellite-note">
                        Satellite image at zoom 15 (0.25 mile radius buffer)
                    </p>
                </div>
            </div>
"""

html_content += """
        </div>
        
        <div class="summary-table">
            <h2>Summary Statistics</h2>
            <table>
                <thead>
                    <tr>
                        <th>Team</th>
                        <th>Total Features</th>
                        <th>Dominant Land Use</th>
                        <th>Data Quality</th>
                    </tr>
                </thead>
                <tbody>
"""

for result in sorted(successful_results, key=lambda x: x['features'], reverse=True):
    quality = "High" if result['features'] > 100 else "Medium" if result['features'] > 30 else "Low"
    html_content += f"""
                    <tr>
                        <td><strong>{result['team']}</strong></td>
                        <td>{result['features']}</td>
                        <td>{result['dominant']}</td>
                        <td>{quality}</td>
                    </tr>
"""

html_content += """
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
"""

output_file = 'nfl_satellite_visualization.html'
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"HTML visualization saved to: {output_file}")
print(f"\nOpen 'nfl_satellite_visualization.html' in your browser!")
print(f"Satellite images are stored in 'nfl_satellite_images/' folder")