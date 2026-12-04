"""Regenerate publication figures exclusively from saved benchmark outputs."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.titleweight':'bold'})
NAVY,TEAL,ORANGE='#17334c','#07817c','#c16a28'

def save(fig,name):
    out=ROOT/'docs/figures';out.mkdir(parents=True,exist_ok=True)
    fig.savefig(out/(name+'.svg'),bbox_inches='tight');fig.savefig(out/(name+'.png'),dpi=180,bbox_inches='tight');plt.close(fig)

def main():
    d=json.loads((ROOT/'docs/results/summary.json').read_text());v={x['variant']['name']:x for x in d['variants']}
    names=['single_t060_s1','source_t060_s2','strict_t060_s2','strict_t060_s3']
    labels=['One frame','Source two frames','Strict two frames','Strict three frames']
    vals=np.array([v[n]['f1']*100 for n in names]);ci=np.array([v[n]['f1_95_ci'] for n in names])*100
    fig,ax=plt.subplots(figsize=(9,4.5));ax.barh(labels,vals,color=[ORANGE,NAVY,TEAL,TEAL]);ax.errorbar(vals,range(4),xerr=[vals-ci[:,0],ci[:,1]-vals],fmt='none',ecolor='#222',capsize=4)
    ax.set(xlim=(0,100),xlabel='Identification F1 (%)',title='Confirmation policy changes error and rejection behavior');ax.invert_yaxis()
    for i,x in enumerate(vals):ax.text(x+6,i,f'{x:.1f}%',va='center')
    fig.text(.02,-.04,'800 synthetic episodes. Intervals: 1,000 episode-bootstrap resamples; fixed generated rosters.',fontsize=9);save(fig,'ablation_f1')
    names=['strict_t050_s2','strict_t060_s2','strict_t070_s2','strict_t080_s2'];xs=[.5,.6,.7,.8]
    fig,ax=plt.subplots(figsize=(8.2,4.5));ax.plot(xs,[100*v[n]['recall'] for n in names],'-o',color=TEAL,label='Correct known / 500 known episodes');ax.plot(xs,[100*v[n]['unknown_false_accept_rate'] for n in names],'-s',color=ORANGE,label='Accepted unknown / 300 unknown episodes')
    ax.set(ylim=(-2,102),xticks=xs,xlabel='Cosine threshold',ylabel='Episode rate (%)',title='Raising the threshold trades acceptance for rejection');ax.legend(frameon=False,fontsize=9)
    for n,x in zip(names,xs):ax.annotate(f"{100*v[n]['recall']:.1f}",(x,100*v[n]['recall']),xytext=(0,10),textcoords='offset points',ha='center',fontsize=9)
    fig.text(.02,-.04,'Strict two-frame policy. Constructed stress conditions; these are not measured facial-recognition rates.',fontsize=9);save(fig,'threshold_tradeoff')
    fig,ax=plt.subplots(figsize=(8.2,4.5));x=[t['roster_identities'] for t in d['timing']];ax.plot(x,[t['median_ms'] for t in d['timing']],'-o',label='Median',color=NAVY);ax.plot(x,[t['p95_ms'] for t in d['timing']],'-s',label='95th percentile',color=TEAL)
    ax.set(xlabel='Roster identities (three templates each)',ylabel='CPU lookup time (ms)',xticks=x,title='Lookup cost grows with roster size');ax.legend(frameon=False)
    fig.text(.02,-.04,'200 measurements after 30 warm-ups per size. Python/NumPy host timing; excludes inference and glasses.',fontsize=9);save(fig,'lookup_latency')
    conditions=['clean_known','borderline_known','weak_known','interrupted_known','identity_switch_known','random_unknown','transient_impostor','persistent_impostor']
    names=['single_t060_s1','source_t060_s2','strict_t060_s2','strict_t060_s3'];matrix=[]
    for n in names:
        matrix.append([next(t for t in d['conditions'] if t['variant']==n and t['condition']==c)['overall_correct_rate']*100 for c in conditions])
    fig,ax=plt.subplots(figsize=(11,4.3));im=ax.imshow(matrix,vmin=0,vmax=100,cmap='YlGnBu',aspect='auto');ax.set_xticks(range(8),[x.replace('_','\n') for x in conditions],fontsize=9);ax.set_yticks(range(4),['One frame','Source two','Strict two','Strict three'])
    for i,row in enumerate(matrix):
        for j,val in enumerate(row):ax.text(j,i,f'{val:.0f}%',ha='center',va='center',color='white' if val>65 else '#132b40',fontsize=10)
    ax.set_title('Condition-level correctness exposes persistent confusers');fig.colorbar(im,ax=ax,label='Correct episodes (%)',shrink=.8)
    fig.text(.02,-.07,'100 episodes per condition. A known episode requires correct identification; an unknown episode requires abstention.',fontsize=9);save(fig,'condition_errors')
if __name__=='__main__':main()
