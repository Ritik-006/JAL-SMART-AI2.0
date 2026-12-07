"""Explainable JAL-SMART prototype models. Heuristics are NOT agronomic certification."""
import os, joblib, numpy as np
from PIL import Image
from skimage.feature import hog
from skimage.color import rgb2gray
ROOT=os.path.dirname(os.path.dirname(__file__))
WATER_MODEL=os.path.join(ROOT,"models","water_screening.joblib")
DISEASE_MODEL=os.path.join(ROOT,"models","crop_disease_hog.joblib")

def water_screen(ph,ec,tds):
    if os.path.exists(WATER_MODEL):
        try: label=joblib.load(WATER_MODEL).predict([[ph,ec,tds]])[0]
        except Exception: label=None
    else: label=None
    if label is None:
        if ph<6 or ph>8.5 or ec>3 or tds>2000: label="Needs laboratory review"
        elif ph<6.5 or ph>8 or ec>1.5 or tds>1000: label="Caution"
        else: label="Within prototype screening band"
    return {"label":str(label),"note":"Screening only. pH, EC and TDS do not establish drinking-water safety or complete irrigation suitability. Obtain a laboratory test including locally relevant ions/contaminants."}

def irrigation(crop,moisture,temp,rain,stage="vegetative",area=1):
    base={"Sugarcane":28,"Maize":22,"Soybean":18,"Groundnut":18,"Vegetables":24,"Grapes":20,"Pomegranate":18,"Other":18}.get(crop,18)
    stage_factor={"seedling":.75,"vegetative":1.0,"flowering":1.15,"fruiting":1.1,"maturity":.8}.get(stage,1)
    dry=max(0,min(1.5,(55-float(moisture))/35))
    heat=max(.75,min(1.35,1+(float(temp)-28)*.018))
    rain_credit=min(base*.7,float(rain)*.65)
    mm=round(max(0,base*dry*heat*stage_factor-rain_credit),1)
    # approximate litres: 1 mm over 1 acre = 4046.86 litres
    return {"mm":mm,"litres_per_acre":round(mm*4046.86),"litres_for_area":round(mm*4046.86*max(.01,float(area))),"basis":"Prototype planning estimate; not calibrated ETc."}

def soil_fertilizer(ph,n,p,k,oc,crop):
    tips=[]
    if float(ph)<5.5: tips.append("Acidic-soil flag: ask a soil laboratory/agronomist whether liming is appropriate.")
    elif float(ph)>8: tips.append("Alkaline-soil flag: check micronutrient availability with a laboratory.")
    else: tips.append("Entered pH falls in the prototype's broad screening interval.")
    for name,val in [("Nitrogen",n),("Phosphorus",p),("Potassium",k)]:
        if float(val)<20: tips.append(f"{name} appears low under the demo threshold. Confirm unit and lab rating before applying fertiliser.")
    if float(oc)<.5: tips.append("Low organic-carbon flag under demo threshold; discuss locally suitable organic-matter practices.")
    tips.append(f"Crop selected: {crop}. No fertiliser dose is prescribed because soil-test units, crop stage and local recommendations must be verified.")
    return tips

def crop_fit(ph,ec,moisture,rain):
    profiles={"Maize":(6,7.5,1.7,350),"Soybean":(6,7.5,1.5,300),"Groundnut":(5.8,7.2,1.4,250),"Pomegranate":(6,8,2.2,250),"Vegetables":(6,7.5,1.8,400),"Sugarcane":(6,8,2.8,700),"Grapes":(6,7.8,1.8,300)}
    out=[]
    for crop,(lo,hi,salt,rneed) in profiles.items():
        score=100
        if ph<lo: score-=min(30,(lo-ph)*12)
        if ph>hi: score-=min(30,(ph-hi)*12)
        if ec>salt: score-=min(35,(ec-salt)*18)
        if moisture<20: score-=8
        if rain<rneed*.5: score-=10
        out.append({"crop":crop,"score":int(max(0,round(score)))})
    return sorted(out,key=lambda x:x["score"],reverse=True)[:5]

def risk_score(water_label,moisture,rain,groundwater_depth,soil_ph):
    score=10; reasons=[]
    if water_label=="Needs laboratory review": score+=30; reasons.append("Water readings need laboratory review")
    elif water_label=="Caution": score+=15; reasons.append("Water readings fall in caution band")
    if moisture<15: score+=20; reasons.append("Low entered soil moisture")
    if rain<10: score+=10; reasons.append("Low recent rainfall entered")
    if groundwater_depth is not None and groundwater_depth>30: score+=15; reasons.append("Recorded groundwater depth is high")
    if soil_ph<5.5 or soil_ph>8.5: score+=10; reasons.append("Soil pH is outside broad demo range")
    score=min(100,score)
    level="Low" if score<30 else "Moderate" if score<60 else "High"
    return {"score":score,"level":level,"reasons":reasons or ["No major flags from entered prototype values"],"note":"Indicative prototype score, not a validated prediction."}

def yield_estimate(crop,area,baseline,health_factor=1.0):
    # baseline is user-supplied kg/acre from local historical records, not a universal yield.
    val=max(0,float(area)*float(baseline)*max(.4,min(1.2,float(health_factor))))
    return {"estimated_kg":round(val),"baseline_kg_per_acre":float(baseline),"note":"Illustrative estimate using a user-supplied local baseline. Not a guaranteed yield forecast."}

def disease_predict(file_path):
    if not os.path.exists(DISEASE_MODEL):
        return {"status":"not_trained","message":"No locally trained crop-image model is installed yet. Image was received, but the app will not invent a disease diagnosis. Train the model with verified, labelled crop images using train_disease_model.py."}
    model=joblib.load(DISEASE_MODEL)
    im=Image.open(file_path).convert("RGB").resize((128,128))
    arr=np.asarray(im)
    feat=hog(rgb2gray(arr),pixels_per_cell=(8,8),cells_per_block=(2,2),feature_vector=True)
    pred=model.predict([feat])[0]
    confidence=float(max(model.predict_proba([feat])[0])) if hasattr(model,"predict_proba") else None
    return {"status":"prediction","label":str(pred),"confidence":round(confidence,3) if confidence is not None else None,"message":"Image-model output is a preliminary visual screening result. Confirm with an agricultural expert."}
