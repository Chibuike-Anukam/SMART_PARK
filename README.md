<h1 align="center">SMART_PARK</h1>

Find available parking spots in a lot using computer vision, then guide drivers to an open space with pathfinding on an interactive map.

<div align="center">
Check out the
<a href="https://www.tldraw.com/f/RLgCVKEbHXMaHdycuMuwp?d=v337.-8.1762.1186.page">Ideaboard</a>
💡
</div>

<!-- [SmartPark Ideaboard](https://www.tldraw.com/f/RLgCVKEbHXMaHdycuMuwp?d=v337.-8.1762.1186.page) -->

## What the system does

SMART_PARK combines overhead (or elevated) camera imagery of a parking lot with object detection and graph-based routing.

The intended pipeline is:

1. **Capture**: Multiple images or video frames cover the lot from different viewpoints.
2. **Stitch**: Overlapping views are merged into one bird's-eye panorama of the lot.
3. **Detect**: A trained model labels each region as **occupied** (parked car) or **free** (open spot).
4. **Route**: A pathfinding algorithm computes a drivable path from an entrance (or the user's location) to a chosen free spot.
5. **Display**: A web app renders the lot map, spot availability, and the recommended path.

## Architecture

```mermaid
flowchart LR
  subgraph capture [Capture]
    C1[Camera 1]
    C2[Camera 2]
    Cn[Camera n]
  end

  subgraph cv [Computer vision]
    ST[OpenCV stitcher]
    YOLO[YOLO detector]
    MAP[Spot occupancy map]
  end

  subgraph backend [Backend]
    GRAPH[Parking lot graph & sim]
    ASTAR["A* pathfinding"]
    DJIK["Dijikstra pathfinding"]
    API[REST / WebSocket API]
  end

  subgraph client [Web client]
    UI[Interactive map UI]
  end

  C1 --> ST
  C2 --> ST
  Cn --> ST
  ST --> YOLO
  YOLO --> MAP
  MAP --> GRAPH
  GRAPH --> ASTAR
  GRAPH --> DJIK
  DJIK --> API
  ASTAR --> API
  API --> UI
```

## Setup

⚠️ Ensure you have [git](https://git-scm.com/install/) and [python (3.14.6)](https://www.python.org/downloads/release/python-3146/) installed before proceeding!

### 1. Clone the Repository and `cd` into it.

```bash
git clone https://github.com/Chibuike-Anukam/SMART_PARK.git
cd SMART_PARK
```

### 2. Create a Virtual Environment

```bash
py -3.14 -m venv .venv
```

### 3. Activate the Virtual Environment

For Windows Users:
```bash
./.venv/Scripts/Activate.ps1
```

For Linux & macOS Users (Bash/Zsh):
```bash
source .venv/bin/activate
```

### 4. Install the Requirements

```bash
python -m pip install -r requirements.txt
```

### 5. Go to Computer Vision (CV) Setup

[Computer Vision (CV)](src/cv/README.md)
