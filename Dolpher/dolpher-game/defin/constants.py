# defin/constants.py
from pathlib import Path

TILE = 48
COLS = 13
LANE_LAYOUT = [
    'HOMES',
    'RIVER','RIVER','RIVER','RIVER','RIVER',
    'SAFE',
    'ROAD','ROAD','ROAD','ROAD','ROAD',
    'SAFE',
]
ROWS = len(LANE_LAYOUT)
WIDTH = COLS * TILE
HEIGHT = ROWS * TILE

POINT_PER_NEW_ROW = 10
POINT_PER_HOME = 200
TIME_PER_ATTEMPT = 60.0
HOME_COLS = [1, 4, 6, 8, 11]

# Colors (opcional)
BG_DARK    = (18, 22, 28)
SAFE_GRASS = (236, 226, 198)
ROAD_GRAY  = (30, 90, 140)
WATER_BLUE = (30, 90, 140)
HOME_GREEN = (236, 226, 198)
WHITE      = (235, 235, 235)
RED        = (220, 50, 50)
