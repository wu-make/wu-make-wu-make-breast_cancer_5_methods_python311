# -*- coding: utf-8 -*-
from pathlib import Path
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, roc_curve, classification_report, ConfusionMatrixDisplay
RANDOM_STATE=42
CLASS_NAMES=np.array(['malignant','benign'])
MEASUREMENT_NOISE_STD=0.35
N_RANDOM_NOISE_FEATURES=30
def ensure_dir(p):
    p=Path(p); p.mkdir(parents=True,exist_ok=True); return p
def get_dataset():
    d=load_breast_cancer(); X=d.data.astype(float); y=d.target; fn=np.array(d.feature_names); tn=np.array(d.target_names)
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,stratify=y,random_state=RANDOM_STATE)

    # Preprocessing is fitted on training data only to keep the test set independent.
    imputer=SimpleImputer(strategy='median')
    Xtr=imputer.fit_transform(Xtr); Xte=imputer.transform(Xte)

    rng=np.random.default_rng(RANDOM_STATE)
    scale=Xtr.std(axis=0,ddof=0)+1e-12
    Xtr=Xtr+rng.normal(0,MEASUREMENT_NOISE_STD*scale,size=Xtr.shape)
    Xte=Xte+rng.normal(0,MEASUREMENT_NOISE_STD*scale,size=Xte.shape)

    tr_noise=rng.normal(0,1,size=(Xtr.shape[0],N_RANDOM_NOISE_FEATURES))
    te_noise=rng.normal(0,1,size=(Xte.shape[0],N_RANDOM_NOISE_FEATURES))
    Xtr=np.c_[Xtr,tr_noise]; Xte=np.c_[Xte,te_noise]
    noise_names=np.array([f'random_noise_{i+1:02d}' for i in range(N_RANDOM_NOISE_FEATURES)])
    fn=np.r_[fn,noise_names]
    X_vis=np.r_[Xtr,Xte]; y_vis=np.r_[ytr,yte]
    return X_vis,y_vis,Xtr,Xte,ytr,yte,fn,tn
def preprocessing_summary():
    return {
        'random_state':RANDOM_STATE,
        'test_size':0.2,
        'split':'stratified',
        'imputation':'median fitted on training set',
        'measurement_noise_std_ratio':MEASUREMENT_NOISE_STD,
        'random_noise_feature_count':N_RANDOM_NOISE_FEATURES,
        'final_feature_count':30+N_RANDOM_NOISE_FEATURES
    }
def evaluate(model,Xtr,Xte,ytr,yte,out,name):
    out=ensure_dir(out); t=time.time(); model.fit(Xtr,ytr); train=time.time()-t; t=time.time(); pred=model.predict(Xte); infer=time.time()-t
    score=model.predict_proba(Xte)[:,1] if hasattr(model,'predict_proba') else pred
    m={'Accuracy':accuracy_score(yte,pred),'Precision':precision_score(yte,pred,zero_division=0),'Recall':recall_score(yte,pred,zero_division=0),'F1-score':f1_score(yte,pred,zero_division=0),'AUC':roc_auc_score(yte,score),'Malignant Precision':precision_score(yte,pred,pos_label=0,zero_division=0),'Malignant Recall':recall_score(yte,pred,pos_label=0,zero_division=0),'Malignant F1-score':f1_score(yte,pred,pos_label=0,zero_division=0),'Train Time(s)':train,'Inference Time(s)':infer}
    pd.DataFrame([m]).to_csv(out/f'{name}_metrics.csv',index=False,encoding='utf-8-sig')
    (out/f'{name}_classification_report.txt').write_text(classification_report(yte,pred,target_names=['malignant','benign'],digits=4),encoding='utf-8')
    fig,ax=plt.subplots(figsize=(6,5)); ConfusionMatrixDisplay(confusion_matrix(yte,pred),display_labels=['malignant','benign']).plot(values_format='d',ax=ax); ax.set_title('Confusion Matrix - '+name); plt.tight_layout(); plt.savefig(out/f'{name}_confusion_matrix.png',dpi=300); plt.close()
    fpr,tpr,_=roc_curve(yte,score); plt.figure(figsize=(6,5)); plt.plot(fpr,tpr,label=f'{name}, AUC={m["AUC"]:.4f}'); plt.plot([0,1],[0,1],'--',label='Random Guess'); plt.xlabel('False Positive Rate'); plt.ylabel('True Positive Rate'); plt.title('ROC Curve - '+name); plt.legend(); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(out/f'{name}_roc_curve.png',dpi=300); plt.close()
    keys=['Accuracy','Precision','Recall','F1-score','AUC']; vals=[m[k] for k in keys]; plt.figure(figsize=(7,5)); bars=plt.bar(keys,vals); plt.ylim(0,1.05); plt.ylabel('Score'); plt.title('Evaluation Metrics - '+name)
    for b,v in zip(bars,vals): plt.text(b.get_x()+b.get_width()/2,v+.015,f'{v:.4f}',ha='center',fontsize=9)
    plt.tight_layout(); plt.savefig(out/f'{name}_metrics_bar.png',dpi=300); plt.close()
    print('\n'+name, m); return m,pred,score
def selected_csv(out,name,fn,mask):
    sel=fn[mask]; pd.DataFrame({'selected_feature_index':np.where(mask)[0],'selected_feature_name':sel}).to_csv(Path(out)/f'{name}_selected_features.csv',index=False,encoding='utf-8-sig'); return sel
def conv_plot(hist,out,name,ylabel='Fitness'):
    plt.figure(figsize=(7,5)); plt.plot(range(1,len(hist)+1),hist,marker='o'); plt.xlabel('Iteration'); plt.ylabel(ylabel); plt.title('Convergence Curve - '+name); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(Path(out)/f'{name}_convergence_curve.png',dpi=300); plt.close()
def detection_plot(model,Xtr0,Xte0,yte,fn,out,name,mask=None,ids=(0,1)):
    out=ensure_dir(out); mask=np.ones(Xtr0.shape[1],dtype=bool) if mask is None else mask; Xtr=Xtr0[:,mask]; Xte=Xte0[:,mask]; names=fn[mask]; n=min(10,Xte.shape[1]); mu=Xtr[:,:n].mean(0); sd=Xtr[:,:n].std(0)+1e-12; rows=[]
    for sid in ids:
        x=Xte[sid:sid+1]; pred=int(model.predict(x)[0]); prob=model.predict_proba(x)[0] if hasattr(model,'predict_proba') else np.array([1-pred,pred]); true=int(yte[sid]); z=(Xte[sid,:n]-mu)/sd
        rows.append({'sample_index_in_test_set':sid,'true_label':CLASS_NAMES[true],'predicted_label':CLASS_NAMES[pred],'prob_malignant':float(prob[0]),'prob_benign':float(prob[1]),'correct':bool(true==pred)})
        fig,ax=plt.subplots(1,2,figsize=(12,4.8)); ax[0].bar(['malignant','benign'],[prob[0],prob[1]]); ax[0].set_ylim(0,1.05); ax[0].set_ylabel('Predicted Probability'); ax[0].set_title(f'Test Sample {sid}\nTrue: {CLASS_NAMES[true]}, Pred: {CLASS_NAMES[pred]}')
        for i,v in enumerate([prob[0],prob[1]]): ax[0].text(i,v+.02,f'{v:.3f}',ha='center')
        ax[1].barh(range(n),z); ax[1].axvline(0,ls='--',lw=1); ax[1].set_yticks(range(n)); ax[1].set_yticklabels(names[:n],fontsize=8); ax[1].invert_yaxis(); ax[1].set_xlabel('Standardized Deviation from Training Mean'); ax[1].set_title('Feature Profile of This Tumor Sample'); plt.tight_layout(); plt.savefig(out/f'{name}_test_sample_{sid}_detection.png',dpi=300); plt.close()
    pd.DataFrame(rows).to_csv(out/f'{name}_test_sample_detection_results.csv',index=False,encoding='utf-8-sig')
