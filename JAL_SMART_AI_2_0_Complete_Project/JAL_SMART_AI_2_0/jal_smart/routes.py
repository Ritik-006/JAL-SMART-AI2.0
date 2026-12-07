import os, json, urllib.request, urllib.parse, datetime
from flask import Blueprint, render_template, request, jsonify, current_app
from werkzeug.utils import secure_filename
from .db import get_db
from .ai import water_screen,irrigation,soil_fertilizer,crop_fit,risk_score,yield_estimate,disease_predict
bp=Blueprint("main",__name__)

@bp.get("/")
def home(): return render_template("index.html")
@bp.get("/manifest.webmanifest")
def manifest(): return current_app.send_static_file("manifest.webmanifest")
@bp.get("/api/health")
def health(): return jsonify({"status":"ok","app":"JAL-SMART AI 2.0"})
@bp.post("/api/analyze")
def analyze():
    d=request.get_json(silent=True) or request.form.to_dict()
    keys=["water_ph","ec","tds","soil_ph","moisture","rainfall","temperature","crop","area","nitrogen","phosphorus","potassium","organic_carbon"]
    missing=[k for k in keys if d.get(k) in (None,"")]
    if missing:return jsonify(error="Missing fields",fields=missing),400
    try:
        f={k:float(d[k]) for k in keys if k!="crop"}; crop=str(d["crop"])
        w=water_screen(f["water_ph"],f["ec"],f["tds"])
        irr=irrigation(crop,f["moisture"],f["temperature"],f["rainfall"],d.get("stage","vegetative"),f["area"])
        soil=soil_fertilizer(f["soil_ph"],f["nitrogen"],f["phosphorus"],f["potassium"],f["organic_carbon"],crop)
        crops=crop_fit(f["soil_ph"],f["ec"],f["moisture"],f["rainfall"])
        risk=risk_score(w["label"],f["moisture"],f["rainfall"],None,f["soil_ph"])
        y=yield_estimate(crop,f["area"],float(d.get("baseline_yield",1000)),float(d.get("health_factor",1)))
        db=get_db()
        db.execute("INSERT INTO farm_analyses(farmer,village,crop,water_ph,ec,tds,soil_ph,moisture,rainfall,water_status,irrigation_mm,risk_score,yield_estimate) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (d.get("farmer","Demo Farmer"),d.get("village","Belagavi"),crop,f["water_ph"],f["ec"],f["tds"],f["soil_ph"],f["moisture"],f["rainfall"],w["label"],irr["mm"],risk["score"],y["estimated_kg"]))
        db.commit()
        return jsonify(water=w,irrigation=irr,soil_fertilizer=soil,crop_fit=crops,risk=risk,yield_estimate=y)
    except (ValueError,TypeError) as e:return jsonify(error="Invalid numeric input",detail=str(e)),400

@bp.post("/api/disease")
def disease():
    file=request.files.get("image")
    if not file:return jsonify(error="Upload a crop image"),400
    if not file.filename.lower().endswith((".jpg",".jpeg",".png",".webp")):return jsonify(error="Use JPG, PNG or WEBP image"),400
    name=secure_filename(file.filename); path=os.path.join(current_app.config["UPLOAD_FOLDER"],name); file.save(path)
    try:return jsonify(disease_predict(path))
    except Exception as e:return jsonify(error="Image could not be analysed",detail=str(e)),400

@bp.get("/api/weather")
def weather():
    # Open-Meteo public forecast endpoint; fallback is explicit demo data.
    lat=request.args.get("lat","15.8497"); lon=request.args.get("lon","74.4977")
    url=f"https://api.open-meteo.com/v1/forecast?latitude={urllib.parse.quote(lat)}&longitude={urllib.parse.quote(lon)}&daily=precipitation_sum,temperature_2m_max,et0_fao_evapotranspiration&forecast_days=5&timezone=Asia%2FKolkata"
    try:
        with urllib.request.urlopen(url,timeout=5) as r: data=json.loads(r.read().decode())
        return jsonify(source="Open-Meteo",data=data)
    except Exception:
        return jsonify(source="DEMO FALLBACK - NOT LIVE WEATHER",data={"daily":{"time":["Demo day 1","Demo day 2","Demo day 3"],"precipitation_sum":[0,8,2],"temperature_2m_max":[31,29,30],"et0_fao_evapotranspiration":[5,4,4.5]}})

@bp.post("/api/groundwater")
def groundwater():
    d=request.get_json(force=True)
    try:
        db=get_db(); db.execute("INSERT INTO groundwater(village,well_name,water_level_m,observation_date,notes) VALUES(?,?,?,?,?)",
        (d["village"],d["well_name"],float(d["water_level_m"]),d.get("date",datetime.date.today().isoformat()),d.get("notes","")))
        db.commit(); return jsonify(saved=True)
    except Exception as e:return jsonify(error=str(e)),400

@bp.get("/api/groundwater")
def groundwater_list():
    rows=get_db().execute("SELECT * FROM groundwater ORDER BY id DESC LIMIT 50").fetchall()
    return jsonify([dict(x) for x in rows])

@bp.post("/api/water-savings")
def savings():
    d=request.get_json(force=True)
    actual=float(d["actual_litres"]); estimated=float(d["estimated_litres"])
    saved=max(0,actual-estimated); excess=max(0,estimated-actual)
    pct=round(saved/actual*100,1) if actual else 0
    db=get_db(); db.execute("INSERT INTO water_usage(farm_name,crop,area_acres,actual_litres,estimated_litres) VALUES(?,?,?,?,?)",
      (d.get("farm_name","Farm"),d.get("crop",""),float(d.get("area_acres",1)),actual,estimated)); db.commit()
    return jsonify({"potential_saving_litres":round(saved),"actual_below_estimate_litres":round(excess),"saving_percent":pct,"note":"Comparison only; verify that the estimate and actual usage cover the same period and field."})

@bp.get("/api/history")
def history():
    rows=get_db().execute("SELECT * FROM farm_analyses ORDER BY id DESC LIMIT 30").fetchall()
    return jsonify([dict(x) for x in rows])

@bp.get("/api/market")
def market():
    # Static illustrative entries until an authorised live mandi-price API is configured.
    return jsonify(source="ILLUSTRATIVE DEMO DATA - NOT LIVE PRICES",updated="Demo dataset",items=[
      {"crop":"Maize","market":"Belagavi (sample)","price":2250,"unit":"₹/quintal"},
      {"crop":"Soybean","market":"Belagavi (sample)","price":4600,"unit":"₹/quintal"},
      {"crop":"Groundnut","market":"Belagavi (sample)","price":5900,"unit":"₹/quintal"},
      {"crop":"Sugarcane","market":"Belagavi (sample)","price":315,"unit":"₹/quintal"}
    ])

@bp.get("/api/schemes")
def schemes():
    return jsonify(source="Reference links; verify current eligibility and deadlines on official portals",items=[
      {"name":"PM-KISAN","about":"Income support scheme for eligible farmer families","url":"https://pmkisan.gov.in/"},
      {"name":"PMKSY - Per Drop More Crop","about":"Micro-irrigation and water-use efficiency component; check current state implementation","url":"https://pmksy.gov.in/"},
      {"name":"Soil Health Card","about":"Soil testing and nutrient-management information","url":"https://soilhealth.dac.gov.in/"},
      {"name":"Kisan Call Centre","about":"Agriculture advisory helpline information","url":"https://mkisan.gov.in/"},
      {"name":"Karnataka Agriculture Department","about":"State agriculture services and announcements","url":"https://raitamitra.karnataka.gov.in/"}
    ])
