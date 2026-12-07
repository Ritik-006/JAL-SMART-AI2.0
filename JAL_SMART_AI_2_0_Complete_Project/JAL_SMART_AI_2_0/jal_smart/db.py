import sqlite3, os
from flask import current_app, g
DB_PATH=os.path.join(os.path.dirname(os.path.dirname(__file__)),"jal_smart.db")
SCHEMA="""
CREATE TABLE IF NOT EXISTS farm_analyses(
 id INTEGER PRIMARY KEY AUTOINCREMENT, farmer TEXT, village TEXT, crop TEXT,
 water_ph REAL, ec REAL, tds REAL, soil_ph REAL, moisture REAL, rainfall REAL,
 water_status TEXT, irrigation_mm REAL, risk_score INTEGER, yield_estimate REAL,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS groundwater(
 id INTEGER PRIMARY KEY AUTOINCREMENT, village TEXT, well_name TEXT,
 water_level_m REAL, observation_date TEXT, notes TEXT,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS water_usage(
 id INTEGER PRIMARY KEY AUTOINCREMENT, farm_name TEXT, crop TEXT,
 area_acres REAL, actual_litres REAL, estimated_litres REAL,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
"""
def get_db():
    if "db" not in g:
        g.db=sqlite3.connect(DB_PATH); g.db.row_factory=sqlite3.Row
    return g.db
def init_db(app):
    with app.app_context():
        db=sqlite3.connect(DB_PATH); db.executescript(SCHEMA); db.commit(); db.close()
