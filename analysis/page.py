# Page's diversity prediction theorem + error correlation on Sprint Sim data.
import json, sys, statistics as st
from pathlib import Path
rows=[]
for d in Path(sys.argv[1]).glob('sprint-full-*/sprint_results.json'):
    rows+=json.loads(d.read_text())['rows']
def corr(a,b):
    ma,mb=st.mean(a),st.mean(b); sa=sum((x-ma)**2 for x in a)**.5; sb=sum((y-mb)**2 for y in b)**.5
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/(sa*sb) if sa and sb else 0
print("variant stage | indiv_err crowd_err diversity | rho n_eff")
for v in ['S0','S1','S2','S3','S3n']:
    for key in ['r1','final']:
        R=[r for r in rows if r['variant']==v and all(x is not None for x in r[key])]
        ind=st.mean(st.mean((x-r['truth'])**2 for x in r[key]) for r in R)
        div=st.mean(st.mean((x-st.mean(r[key]))**2 for x in r[key]) for r in R)
        crowd=st.mean((st.mean(r[key])-r['truth'])**2 for r in R)
        assert abs(crowd-(ind-div))<1e-9  # the theorem is an identity
        E=[[r[key][i]-r['truth'] for r in R] for i in range(5)]
        rho=st.mean(corr(E[i],E[j]) for i in range(5) for j in range(i+1,5))
        print(f"{v:4}{key:6}| {ind:6.2f} {crowd:6.2f} {div:6.2f} | {rho:.2f} {5/(1+4*rho):.2f}")
