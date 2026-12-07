"""
Train a crop-leaf image classifier from a labelled image folder.

Expected layout:
data/disease_images/
  Healthy/leaf1.jpg
  Tomato_Early_Blight/leaf2.jpg
  ...
Use a verified, permissioned dataset. Do not mix crops/classes or use unverified internet images.
"""
import os, glob, argparse, numpy as np, joblib
from PIL import Image
from skimage.feature import hog
from skimage.color import rgb2gray
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def feature(path):
    im=Image.open(path).convert("RGB").resize((128,128))
    return hog(rgb2gray(np.asarray(im)),pixels_per_cell=(8,8),cells_per_block=(2,2),feature_vector=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--data",default="data/disease_images");args=ap.parse_args()
    X=[];y=[]
    for cls in os.listdir(args.data):
        folder=os.path.join(args.data,cls)
        if not os.path.isdir(folder):continue
        for p in glob.glob(folder+"/**/*",recursive=True):
            if p.lower().endswith((".jpg",".jpeg",".png",".webp")):
                try:X.append(feature(p));y.append(cls)
                except Exception:pass
    if len(set(y))<2 or len(y)<20:raise SystemExit("Need at least 20 images across 2+ labelled classes; more balanced images are strongly recommended.")
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    model=Pipeline([("scale",StandardScaler()),("rf",RandomForestClassifier(n_estimators=250,class_weight="balanced",random_state=42))])
    model.fit(Xtr,ytr);print(classification_report(yte,model.predict(Xte)))
    os.makedirs("models",exist_ok=True);joblib.dump(model,"models/crop_disease_hog.joblib")
    print("Saved model. Test with a separate field dataset before making claims.")
if __name__=="__main__":main()
