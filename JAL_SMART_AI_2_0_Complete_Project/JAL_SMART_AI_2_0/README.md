# JAL-SMART AI 2.0 — Complete Upgrade
Responsive PWA-style web application and Flask backend for a student competition prototype.

## Included modules
1. AI crop image screening: image upload endpoint and HOG + Random Forest training pipeline. No disease prediction is fabricated if no verified local model is installed.
2. Weather-based irrigation: retrieves 5-day Open-Meteo forecast for Belagavi; clearly labelled demo fallback if network/API is unavailable.
3. Multilingual voice assistant: browser speech recognition/synthesis with English, Kannada, Marathi and Hindi locale options. Actual language availability depends on device/browser; current intent responses are a limited prototype, not a full LLM translation service.
4. Farm risk score: transparent heuristic score with reasons.
5. Offline mode: PWA manifest/service worker caches the shell; API features need internet/server availability. Offline form queue/sync is a future enhancement, not yet implemented.
6. Belagavi map: OpenStreetMap/Leaflet view with illustrative markers only.
7. Groundwater monitoring: manual readings stored in SQLite.
8. Fertilizer/soil recommendations: simple flags; no fertiliser dose prescribed.
9. Yield estimate: user-supplied baseline kg/acre multiplied by area and optional health factor; not a trained yield model.
10. Market intelligence: labelled sample values, NOT live prices. Connect a verified Agmarknet/eNAM source before judging this as live.
11. Government scheme finder: official reference links; verify eligibility, deadlines and active guidelines.
12. Water savings calculator: API compares actual and estimated litres for the same period.

## Run on Windows / VS Code
```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python train_water_model.py
python app.py
```
Open http://127.0.0.1:5000

Disease model: collect a properly licensed and expert-labelled image dataset, arrange it:
```text
data/disease_images/
  Healthy/
  Tomato_Early_Blight/
  Tomato_Late_Blight/
```
Then:
```bash
python train_disease_model.py --data data/disease_images
```
At least 20 images over 2+ classes are required by the script; this is only a minimum to run, not a scientifically adequate dataset. Use a much larger balanced dataset, split by farm/source to avoid leakage, and report per-class precision/recall on an independent test set.

## API routes
- GET `/api/health`
- POST `/api/analyze`
- POST `/api/disease` (multipart form field `image`)
- GET `/api/weather?lat=15.8497&lon=74.4977`
- POST/GET `/api/groundwater`
- POST `/api/water-savings`
- GET `/api/history`
- GET `/api/market`
- GET `/api/schemes`

## Database
SQLite file `jal_smart.db` is created automatically. Tables: `farm_analyses`, `groundwater`, `water_usage`.

## Team of 3–4
A: UI/PWA/mobile testing and language UX.
B: Flask API/database/security.
C: AI/data/model evaluation and agronomy validation.
D (optional): field interviews, official datasets, market/scheme verification and presentation.

## Competition demo plan
1. Run app; open dashboard.
2. Load sample farm values and generate report.
3. Explain water screening, irrigation amount, risk score, crop shortlist, soil observations and yield baseline.
4. Upload a crop image: explain that prediction requires verified labelled model; demonstrate training pipeline using a dataset only if available.
5. Show weather source label; distinguish live forecast from demo fallback.
6. Save groundwater reading; show map sample points are illustrative.
7. Show market sample data is NOT live and schemes link to official portals.
8. Switch voice language and demonstrate browser voice support.
9. Turn network off to demonstrate cached app shell; explain APIs require connection.

## Critical limitations and responsible use
- Water pH/EC/TDS cannot certify drinking water or complete irrigation safety. Need laboratory parameters and expert interpretation.
- Irrigation estimate is heuristic, not calibrated crop evapotranspiration. Needs field area, soil texture, crop stage, irrigation method and local agronomic calibration.
- Disease image model requires locally relevant verified images, balanced classes and independent validation; a leaf image may not distinguish disease from nutrient stress, pests or lighting artefacts.
- Yield model is not trained; output depends on user-entered historical baseline and is not a guaranteed forecast.
- Fertilizer output is a screening checklist, not dose advice.
- Market values are illustrative, not live prices. Do not show them as current market prices.
- Scheme information may change. Verify eligibility, current guidelines and deadlines on official sites.
- Map points are examples, not actual farmer locations. Obtain consent before collecting coordinates.
- PWA caches the frontend only. Offline submissions and automatic sync are not yet built.
- Voice language options depend on browser/device speech services. Assistant responses are limited templates, not a full multilingual conversational AI.

## Before public deployment
Use HTTPS, authentication, secure secret key, CSRF protection, rate limiting, file size/content validation, virus scanning, access controls, backups, privacy notice and explicit consent. Do not deploy debug mode. Add user-level data isolation before real farmer use.
