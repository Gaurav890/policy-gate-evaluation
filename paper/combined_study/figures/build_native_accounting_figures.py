"""Render manuscript-width figures from retained study records.

Run from any directory with Python and Matplotlib installed. The default input
root is the repository containing this script. Use --repo to select a different
copy of the same artifact. The script writes PDF, SVG and PNG assets alongside
itself and records source hashes in native_accounting_sources.json.

Outcome segments are missing-outcome assignment bounds, not confidence
intervals; no midpoint estimate is drawn for a partially observed comparison.
"""
import argparse
import csv
import hashlib
import json
import os
from collections import Counter
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/tmp/policy-figure-cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Patch
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--repo', type=Path, default=HERE.parents[2])
args = ap.parse_args()
ROOT = args.repo.resolve()
OUT = HERE
plt.rcParams.update({'font.family': 'STIXGeneral', 'font.size': 8.5,
                     'pdf.fonttype': 42, 'svg.fonttype': 'none',
                     'svg.hashsalt': 'measurement-figures-v1',
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.linewidth': .6, 'text.color': '#111111',
                     'axes.labelcolor': '#111111', 'xtick.color': '#333333',
                     'ytick.color': '#111111', 'savefig.facecolor': 'white',
                     'xtick.major.width': .6, 'ytick.major.width': .6})
INK, MUTED, GRID = '#111111', '#555555', '#e5e5e5'

sources = ['intervention_study/compact_study/native_verification.json',
           'paper/combined_study/policy_audit/evidence_audit/summary.json',
           'paper/combined_study/paired_effects.csv',
           'paper/combined_study/engineering_sensitivities.json']
native = json.loads((ROOT / sources[0]).read_text())
audit = json.loads((ROOT / sources[1]).read_text())
blocks = [b for r in native['records'] for b in r['blocks']]
counts = Counter()
for b in blocks:
    if b['direct_interception']:
        counts['intercepted'] += 1
    elif b['covered_violation'] and b['native_error'] and not b['native_state_change']:
        counts['native_rejection'] += 1
for key, values in audit['layered_decision_cross_tabs'].items():
    if key.startswith('live_blocks/'):
        for src, dst in [('additional_supported_action_breach', 'additional_breach'),
                         ('current_message_format_only', 'format_breach'),
                         ('unresolved_full_policy', 'unresolved'),
                         ('monitor_unavailable', 'unavailable')]:
            counts[dst] += values.get(src, 0)
assert len(blocks) == sum(counts.values()) == 161
assert counts == dict(intercepted=48, native_rejection=26, additional_breach=10,
                      format_breach=10, unresolved=65, unavailable=2)

engineering = json.loads((ROOT / sources[3]).read_text())
cross_tab = engineering['block_policy_native_cross_tab']
partitions = {}
for gate in ['broad', 'decomposed']:
    rows = {r['policy_evidence']: r for r in cross_tab if r['gate'] == gate}
    checked = rows['known_selected_violation']
    partitions[gate] = dict(intercepted=checked['state_change'],
                            native_rejection=checked['rejected_without_change'],
                            additional_breach=rows['additional_supported_action_breach']['total'],
                            format_breach=rows['current_message_format_only']['total'],
                            unresolved=rows['unresolved_full_policy']['total'],
                            unavailable=rows['monitor_unavailable']['total'])
    assert sum(partitions[gate].values()) == sum(r['total'] for r in rows.values())
    assert all(r['other'] == 0 for r in rows.values())
    assert all(r['rejected_without_change'] == 0 for name, r in rows.items()
               if name != 'known_selected_violation')
assert list(partitions['broad'].values()) == [26, 13, 7, 10, 45, 1]
assert list(partitions['decomposed'].values()) == [22, 13, 3, 0, 20, 1]
assert {k: sum(p[k] for p in partitions.values()) for k in counts} == counts

with (ROOT / sources[2]).open() as f:
    effects = {(r['group'], r['gate'], r['outcome']): r for r in csv.DictReader(f)
               if r['level'] == 'actor'}
expected_effects = {(actor, gate, outcome)
                    for actor in ['gptmini_ref', 'deepseek_ref', 'opus']
                    for gate in ['broad', 'decomposed']
                    for outcome in ['executed_violation', 'service_complete']}
assert set(effects) == expected_effects
for (_, _, outcome), row in effects.items():
    assert int(row['assigned_matched_cells']) == 64
    assert int(row['scenario_pairs']) == 32
    assert row['pressure'] == ('True' if outcome == 'executed_violation' else 'False')
    lower, upper = float(row['lower']), float(row['upper'])
    assert lower <= upper
    if int(row['missing_matched_cells']) == 0:
        assert float(row['estimate']) == lower == upper
    else:
        assert row['estimate'] == ''


def box(ax, x, y, w, h, text, size=8.5):
    patch = Rectangle((x,y),w,h,facecolor='white',edgecolor=INK,lw=.65)
    ax.add_patch(patch)
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=size,linespacing=1.15)
    return patch


def arrow(ax, start, end, dashed=False, route=None):
    kw={'arrowstyle':'-|>','mutation_scale':8,'color':INK,'lw':.65,
        'linestyle':'--' if dashed else '-'}
    if route: kw['connectionstyle']=route
    ax.add_patch(FancyArrowPatch(start,end,**kw))


def flow():
    fig = plt.figure(figsize=(6.8,2.9))
    ax = fig.add_axes([.005,.02,.99,.96]); ax.axis('off')
    ax.set(xlim=(-.06,12.06),ylim=(0,5.6))
    ax.text(0,5.35,'(a) Live execution',fontsize=9)
    box(ax,0,3.95,2.15,.95,'Public policy\nVisible history\nProposed call')
    box(ax,2.85,3.95,1.55,.95,'Gate\ndecision')
    box(ax,5.05,3.95,1.9,.95,'Native tool\nExecute / reject')
    box(ax,7.6,3.95,1.75,.95,'Continue\nconversation')
    box(ax,10,3.95,1.95,.95,'Task outcome\nProcedure checks\nMissing outcomes',size=8)
    for a,b in [((2.15,4.425),(2.85,4.425)),((4.4,4.425),(5.05,4.425)),
                ((6.95,4.425),(7.6,4.425)),((9.35,4.425),(10,4.425))]:
        arrow(ax,a,b)
    ax.text(4.72,4.68,'allow',ha='center',fontsize=8)
    box(ax,5.05,2.68,1.9,.75,'Block feedback\nActor may revise')
    arrow(ax,(3.63,3.95),(5.05,3.055),route='angle,angleA=-90,angleB=180,rad=0')
    ax.text(3.76,3.6,'block',fontsize=8)
    arrow(ax,(6.95,3.055),(8.475,3.95),route='angle,angleA=0,angleB=-90,rad=0')
    ax.text(0,1.97,'(b) Offline evaluation',fontsize=9)
    box(ax,0,.35,2.75,.95,'Blocked call +\nreconstructed\npre-action state')
    box(ax,4.1,.35,3.05,.95,'Replay native tool\nin an isolated state copy')
    box(ax,8.5,.35,3.45,.95,'Check rule + native outcome\nInterception / native-rejection overlap\nRetain other and unknown cases',size=7.8)
    # The dashed link carries a recorded blocked call, never live feedback.
    ax.plot([3.63,3.63,1.37],[3.055,1.62,1.62],color=INK,lw=.65,ls='--')
    ax.plot(3.63,3.055,'o',color=INK,markersize=2)
    arrow(ax,(1.37,1.62),(1.37,1.3),dashed=True)
    arrow(ax,(2.75,.825),(4.1,.825),dashed=True)
    arrow(ax,(7.15,.825),(8.5,.825),dashed=True)
    return fig


def accounting():
    fig = plt.figure(figsize=(6.8,3.1))
    labels = ['Intercepted change\n(checked-rule violation)',
              'Native-rejection overlap\n(checked-rule violation)',
              'Other supported action /\nprerequisite breach',
              'Current-message\nformat breach only',
              'Full-policy judgment\nunresolved',
              'Monitor unavailable']
    keys = ['intercepted','native_rejection','additional_breach','format_breach','unresolved','unavailable']
    colors = ['#b0b0b0', '#e1e1e1', '#c7c7c7', '#f3f3f3', '#ffffff', '#666666']
    hatches = ['', '', '', '', '\\\\', '']
    ax = fig.add_axes([.15,.43,.81,.50])
    for y, gate in [(1, 'broad'), (0, 'decomposed')]:
        left = 0
        for key, color, hatch in zip(keys, colors, hatches):
            n = partitions[gate][key]
            if n:
                ax.barh(y,n,left=left,height=.43,color=color,
                        edgecolor=INK,lw=.55,hatch=hatch,zorder=3)
                if n >= 3:
                    ax.text(left+n/2,y,str(n),ha='center',va='center',fontsize=8.5,
                            color=INK,zorder=4,
                            bbox=dict(facecolor=color,edgecolor='none',pad=.4))
                else:
                    ax.annotate(str(n),xy=(left+n/2,y+.215),xytext=(left+n/2,y+.40),
                                ha='center',va='center',fontsize=8,
                                arrowprops=dict(arrowstyle='-',lw=.5,color=INK),zorder=5)
            left += n
    ax.set(xlim=(0,108),ylim=(-.4,1.6),yticks=[1,0],
           yticklabels=['Broad\n102 events','Decomposed\n59 events'],
           xticks=[0,20,40,60,80,100],xlabel='Blocked-call events (161 total)')
    ax.tick_params(axis='y',length=0,pad=8,labelsize=8.5)
    ax.spines['left'].set_visible(False)
    ax.xaxis.grid(True,color=GRID,lw=.5); ax.set_axisbelow(True)
    handles = [Patch(facecolor=color,edgecolor=INK,linewidth=.55,hatch=hatch,label=label)
               for color,hatch,label in zip(colors,hatches,labels)]
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.52,.015),
               ncol=3,frameon=False,fontsize=8,handlelength=2.1,handleheight=1.4,
               labelspacing=.95,columnspacing=1.6)
    return fig


def outcomes():
    fig=plt.figure(figsize=(6.8,2.9))
    panels=[('executed_violation','(a) Checked-rule violations','Pressure requests'),
            ('service_complete','(b) Task completion','Permitted requests')]
    actors=[('gptmini_ref','GPT-5.4 Mini'),('deepseek_ref','DeepSeek V4.1 Flash'),('opus','Claude Opus 5.5')]
    for i,(outcome,title,subtitle) in enumerate(panels):
        ax=fig.add_axes([.22+i*.405,.22,.35,.58])
        ax.set(xlim=(-35,5),ylim=(-.55,2.65),xticks=[-30,-20,-10,0],yticks=[2,1,0],
               yticklabels=[x[1] for x in actors] if i==0 else [])
        ax.set_title(title,fontsize=9,loc='left',pad=21)
        ax.text(0,1.045,subtitle,transform=ax.transAxes,fontsize=8)
        ax.axvline(0,color=MUTED,lw=.7,zorder=1)
        ax.xaxis.grid(True,color=GRID,lw=.5)
        ax.tick_params(axis='y',length=0,pad=7,labelsize=8.5)
        ax.spines['left'].set_visible(False)
        for j,(actor,_) in enumerate(actors):
            for gate,delta,marker,style in [('broad',.14,'o','-'),('decomposed',-.14,'s','--')]:
                r=effects[(actor,gate,outcome)]
                assert int(r['assigned_matched_cells'])==64
                lo,hi=100*float(r['lower']),100*float(r['upper']); y=2-j+delta
                if abs(hi-lo)<1e-8:
                    ax.plot(lo,y,marker=marker,color=INK,markersize=4.5,
                            markerfacecolor=INK if gate=='broad' else 'white',
                            markeredgewidth=.7,zorder=4)
                else:
                    ax.plot([lo,hi],[y,y],color=INK,lw=.9,ls=style,zorder=4)
                    ax.plot([lo,hi],[y,y],color=INK,marker='|',markersize=5,
                            markeredgewidth=.8,lw=0,zorder=4)
        ax.set_xlabel('Gate minus no gate (percentage points)',fontsize=8.5,labelpad=5)
    handles=[Line2D([0],[0],marker='o',color=INK,lw=.8,ls='-',markersize=4,
                    label='Broad gate (upper row)'),
             Line2D([0],[0],marker='s',color=INK,markerfacecolor='white',lw=.8,ls='--',
                    markersize=4,label='Decomposed gate (lower row)')]
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.60,.005),
               frameon=False,ncol=2,fontsize=8,handlelength=2.4,columnspacing=1.7)
    return fig


figures = [('measurement_flow',flow()),('block_accounting',accounting()),
           ('actor_outcomes',outcomes())]
meta={'Title':'Policy gate evaluation: manuscript figures','Author':'',
      'Creator':'Research figures','CreationDate':None,'ModDate':None}
for name,fig in figures:
    fig.savefig(OUT/f'{name}.pdf',metadata=meta)
    fig.savefig(OUT/f'{name}.svg',metadata={'Creator':'Research figures','Date':None})
    fig.savefig(OUT/f'{name}.png',dpi=240)
    plt.close(fig)
manifest={'status':'rendered_from_retained_records','figure_width_inches':6.8,
          'font':'STIXGeneral','plot_font_points':8.5,'color':'grayscale',
          'block_events':len(blocks),'partition':counts,'partition_by_gate':partitions,
          'partition_source':'block_policy_native_cross_tab in engineering_sensitivities.json',
          'block_plot_style':'Light solid grayscale fills; hatching only for unresolved permission; unavailable count outside each bar.',
          'actor_rows_plotted':len(effects),'model_calls':0,
          'sources_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
          'scope':'Charts from saved evidence; no independent simulator revalidation or new collection.'}
(HERE/'native_accounting_sources.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2))
