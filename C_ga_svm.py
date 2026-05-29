# -*- coding: utf-8 -*-
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from common_utils import *
def fit_score(mask,Xa,Xv,ya,yv):
    if mask.sum()==0: return 0
    m=Pipeline([('scaler',StandardScaler()),('svm',SVC(kernel='rbf',C=1,gamma='scale',probability=False,random_state=RANDOM_STATE))]); m.fit(Xa[:,mask],ya); acc=accuracy_score(yv,m.predict(Xv[:,mask])); return .98*acc+.02*(1-mask.sum()/len(mask))
def select(Xtr,ytr,pop=12,gen=10):
    rng=np.random.default_rng(RANDOM_STATE); n=Xtr.shape[1]; Xa,Xv,ya,yv=train_test_split(Xtr,ytr,test_size=.25,stratify=ytr,random_state=RANDOM_STATE)
    P=rng.random((pop,n))>.5; P[:,0]=True; best=P[0].copy(); bf=-1; hist=[]
    for g in range(gen):
        F=np.array([fit_score(i,Xa,Xv,ya,yv) for i in P]); idx=int(F.argmax())
        if F[idx]>bf: bf=float(F[idx]); best=P[idx].copy()
        hist.append(bf); probs=F-F.min()+1e-6; probs=probs/probs.sum(); new=[best.copy()]
        while len(new)<pop:
            p1,p2=P[rng.choice(pop,2,p=probs)]; cut=rng.integers(1,n); ch=np.r_[p1[:cut],p2[cut:]].copy(); mut=rng.random(n)<.06; ch[mut]=~ch[mut]
            if ch.sum()==0: ch[rng.integers(0,n)]=True
            new.append(ch)
        P=np.array(new,dtype=bool); print(f'GA generation {g+1:02d}/{gen}, best_fitness={bf:.4f}, selected={best.sum()}')
    return best,hist
def main():
    out=ensure_dir('outputs/C_ga_svm'); X,y,Xtr,Xte,ytr,yte,fn,tn=get_dataset(); mask,hist=select(Xtr,ytr); selected_csv(out,'C_ga_svm',fn,mask); conv_plot(hist,out,'C_ga_svm')
    model=Pipeline([('scaler',StandardScaler()),('svm',SVC(kernel='rbf',C=1,gamma='scale',probability=True,random_state=RANDOM_STATE))]); evaluate(model,Xtr[:,mask],Xte[:,mask],ytr,yte,out,'C_ga_svm'); detection_plot(model,Xtr,Xte,yte,fn,out,'C_ga_svm',mask=mask); print('Selected features:',fn[mask])
if __name__=='__main__': main()
