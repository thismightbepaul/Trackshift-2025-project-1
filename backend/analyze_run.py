"""
Lightweight analyzer that loads the consolidated replay and prints basic summaries.
Saves a small JSON summary to analytics_output/summary.json
"""
import os, json, statistics
OUT = os.path.join(os.path.dirname(__file__), 'analytics_output')

def analyze(replay_path=None):
    # find latest final json
    if replay_path is None:
        candidates = [f for f in os.listdir(OUT) if f.endswith('_final.json')]
        candidates = sorted(candidates)
        if not candidates:
            print("No replay found in", OUT)
            return
        replay_path = os.path.join(OUT, candidates[-1])
    print("Analyzing", replay_path)
    with open(replay_path,'r',encoding='utf-8') as fh:
        data = json.load(fh)
    ticks = data.get('ticks',[])
    speeds = []
    events = []
    for t in ticks:
        for c in t.get('cars',[]):
            speeds.append(c.get('speed',0))
        if t.get('events'):
            events.extend(t['events'])
    summary = {
        'total_ticks': len(ticks),
        'avg_speed': statistics.mean(speeds) if speeds else 0,
        'events_count': len(events)
    }
    out_path = os.path.join(OUT,'summary.json')
    with open(out_path,'w',encoding='utf-8') as fh:
        json.dump(summary, fh, indent=2)
    print("Summary saved to", out_path)
    print(summary)

if __name__=='__main__':
    analyze()
