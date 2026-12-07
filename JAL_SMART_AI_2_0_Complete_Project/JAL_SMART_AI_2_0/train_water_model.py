"""Train a demo water screening classifier on synthetic rules only (not validated)."""
import os,numpy as np,joblib
from sklearn.ensemble import RandomForestClassifier
rng=np.random.default_rng(11);n=4000
ph=rng.uniform(4.5,10,n);ec=rng.uniform(.1,5,n);tds=rng.uniform(50,3500,n)
y=[]
for a,b,c in zip(ph,ec,tds):
    y.append("Needs laboratory review" if a<6 or a>8.5 or b>3 or c>2000 else "Caution" if a<6.5 or a>8 or b>1.5 or c>1000 else "Within prototype screening band")
m=RandomForestClassifier(n_estimators=150,random_state=11).fit(np.c_[ph,ec,tds],y)
os.makedirs("models",exist_ok=True);joblib.dump(m,"models/water_screening.joblib")
print("Saved synthetic demonstration model; accuracy is not evidence of field performance.")
