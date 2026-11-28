import csv,pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
base=pathlib.Path(__file__).resolve().parent
rows=list(csv.DictReader((base/'checked/per_capture.csv').open()))
rows=sorted((r for r in rows if int(r['DATA_symbol_errors'])),key=lambda r:int(r['DATA_symbol_errors']),reverse=True)
fig,ax=plt.subplots(figsize=(11,8.5),constrained_layout=True)
ax.barh(range(len(rows)),[int(r['DATA_symbol_errors']) for r in rows],color='#47799b')
ax.set_yticks(range(len(rows)),[r['capture_group'].removeprefix('MLCAP_').removesuffix('_rgb') for r in rows],fontsize=9)
ax.invert_yaxis();ax.set_xlim(0,160)
for i,row in enumerate(rows):ax.text(int(row['DATA_symbol_errors'])+1,i,row['DATA_symbol_errors'],va='center',fontsize=9)
ax.set_xlabel('DATA symbol differences from transferred sender reference / 236 per capture')
ax.set_title('Full RGB corpus: 24 captures with message differences\nReference transfer for these captures is provisional')
ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
fig.savefig(base/'checked/capture_errors.png',dpi=160)
plt.close(fig)
