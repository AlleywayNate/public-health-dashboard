"""Seeds the public health SQLite database."""
import sqlite3, os

DB = os.path.join(os.path.dirname(__file__), "tulsa_health.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS zip_codes (
    zip TEXT PRIMARY KEY, neighborhood TEXT, region TEXT, population INTEGER
);
CREATE TABLE IF NOT EXISTS health_indicators (
    id INTEGER PRIMARY KEY, zip TEXT REFERENCES zip_codes(zip),
    year INTEGER, uninsured_pct REAL, obesity_pct REAL,
    diabetes_pct REAL, mental_health_pct REAL
);
CREATE TABLE IF NOT EXISTS er_visits (
    id INTEGER PRIMARY KEY, zip TEXT REFERENCES zip_codes(zip),
    year INTEGER, category TEXT, visits INTEGER
);
"""

ZIPS = [
    ("74103","Downtown","Central",8420),
    ("74104","Midtown","Central",12850),
    ("74105","South Tulsa","South",22100),
    ("74106","North Tulsa","North",18700),
    ("74107","West Tulsa","West",15300),
    ("74108","East Tulsa","East",14200),
    ("74112","Brookside","Central",16400),
    ("74114","Maple Ridge","Central",9800),
    ("74115","Turley/Mohawk","North",17600),
    ("74119","Cherry Street","Central",7900),
]

INDICATORS = [
    ("74103",2023,22.1,34.2,12.1,18.5), ("74103",2024,21.4,33.8,11.8,18.1),
    ("74104",2023,18.5,31.5,10.8,16.2), ("74104",2024,17.9,30.9,10.4,15.8),
    ("74105",2023,10.2,27.4, 8.5,12.1), ("74105",2024, 9.8,26.9, 8.1,11.7),
    ("74106",2023,28.7,39.1,15.2,22.4), ("74106",2024,27.9,38.5,14.8,21.9),
    ("74107",2023,24.3,36.8,13.4,19.8), ("74107",2024,23.6,36.2,13.0,19.3),
    ("74108",2023,19.8,33.1,11.5,17.4), ("74108",2024,19.1,32.5,11.1,16.9),
    ("74112",2023,14.6,29.8, 9.8,14.5), ("74112",2024,14.1,29.2, 9.4,14.1),
    ("74114",2023, 8.9,24.1, 7.2,10.8), ("74114",2024, 8.4,23.6, 6.9,10.4),
    ("74115",2023,26.4,37.5,14.1,21.0), ("74115",2024,25.7,36.9,13.7,20.5),
    ("74119",2023,12.3,27.9, 9.1,13.7), ("74119",2024,11.8,27.3, 8.7,13.2),
]

ER = [
    ("74106",2023,"Preventable",1240), ("74106",2023,"Chronic",890), ("74106",2023,"Injury",420),
    ("74106",2024,"Preventable",1180), ("74106",2024,"Chronic",875), ("74106",2024,"Injury",405),
    ("74115",2023,"Preventable",1050), ("74115",2023,"Chronic",760), ("74115",2023,"Injury",310),
    ("74107",2023,"Preventable", 920), ("74107",2023,"Chronic",680), ("74107",2023,"Injury",290),
    ("74103",2023,"Preventable", 780), ("74103",2023,"Chronic",510), ("74103",2023,"Injury",220),
    ("74108",2023,"Preventable", 640), ("74108",2023,"Chronic",480), ("74108",2023,"Injury",195),
    ("74104",2023,"Preventable", 580), ("74104",2023,"Chronic",410), ("74104",2023,"Injury",170),
    ("74112",2023,"Preventable", 390), ("74112",2023,"Chronic",295), ("74112",2023,"Injury",140),
    ("74119",2023,"Preventable", 280), ("74119",2023,"Chronic",205), ("74119",2023,"Injury",110),
    ("74105",2023,"Preventable", 310), ("74105",2023,"Chronic",220), ("74105",2023,"Injury",125),
    ("74114",2023,"Preventable", 185), ("74114",2023,"Chronic",140), ("74114",2023,"Injury", 80),
]

if __name__ == "__main__":
    if os.path.exists(DB): os.remove(DB)
    conn = sqlite3.connect(DB)
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO zip_codes VALUES (?,?,?,?)", ZIPS)
    conn.executemany("INSERT INTO health_indicators(zip,year,uninsured_pct,obesity_pct,diabetes_pct,mental_health_pct) VALUES (?,?,?,?,?,?)", INDICATORS)
    conn.executemany("INSERT INTO er_visits(zip,year,category,visits) VALUES (?,?,?,?)", ER)
    conn.commit(); conn.close()
    print(f"Seeded: {DB}")
