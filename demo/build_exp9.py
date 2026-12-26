"""Build the frozen API experiment from the supervised CSV or its Kaggle ZIP."""
from pathlib import Path
from zipfile import ZipFile
import sys,json,hashlib,io
import pandas as pd
import sklearn,joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
COLS=['inter_api_access_duration(sec)','vsession_duration(min)','sequence_length(count)','api_access_uniqueness']
DATASET='API Access Behaviour Anomaly Dataset'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def build(src):
    if src.suffix.lower()=='.zip':
        with ZipFile(src) as z: raw=z.read('supervised_dataset.csv')
    else: raw=src.read_bytes()
    df=pd.read_csv(io.BytesIO(raw)).drop(columns=['Unnamed: 0'])
    counts=df.classification.value_counts().to_dict()
    print(counts)
    if counts!={'normal':1106,'outlier':593}: raise ValueError('Unexpected source distribution')
    df=df.drop_duplicates().dropna(subset=[COLS[0],COLS[3]])
    y=df.classification.map({'normal':0,'outlier':1})
    train,test,yt,ys=train_test_split(df[COLS],y,test_size=.2,stratify=y,random_state=42)
    if len(train)!=1339: raise ValueError('Unexpected split')
    rf=RandomForestClassifier(n_estimators=200,random_state=42,n_jobs=-1).fit(train,yt)
    rf.n_jobs=1
    out=Path(__file__).resolve().parent/'exp9'
    out.mkdir(exist_ok=True)
    test.assign(behavior_label=ys).to_csv(out/'test.csv',index_label='source_row')
    joblib.dump(rf,out/'exp9.joblib',compress=3)
    meta=dict(dataset=DATASET,experiment='Exp 9',features=COLS,source_sha256=hashlib.sha256(raw).hexdigest(),raw_rows=sum(counts.values()),clean_rows=len(df),training_rows=len(train),test_rows=len(test),sklearn=sklearn.__version__,confusion_matrix=confusion_matrix(ys,rf.predict(test)).tolist(),accuracy=rf.score(test,ys),files={name:digest(out/name) for name in ['test.csv','exp9.joblib']})
    (out/'model_config.json').write_text(json.dumps(meta,indent=2))
    print(meta)
if __name__=='__main__': build(Path(sys.argv[1]))
