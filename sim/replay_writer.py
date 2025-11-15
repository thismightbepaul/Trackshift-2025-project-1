"""
ReplayWriter writes tick-by-tick payloads to a jsonl file and consolidates to replay.json at the end.
Safe: always flushes periodically and catches IO errors.
"""
import json, os, time
from typing import Dict, Any, Optional

class ReplayWriter:
    def __init__(self, out_dir, run_id='replay', flush_every=20):
        self.out_dir = out_dir
        os.makedirs(out_dir, exist_ok=True)
        self.run_id = run_id
        self.flush_every = flush_every
        ts = int(time.time())
        self.tmp_path = os.path.join(out_dir, f"{run_id}_{ts}.jsonl")
        self.tick_count = 0
        self.fh = open(self.tmp_path, 'a', encoding='utf-8')

    def write_tick(self, payload: Dict[str,Any]):
        try:
            self.fh.write(json.dumps(payload, default=str) + "\n")
            self.tick_count += 1
            if self.tick_count % self.flush_every == 0:
                self.fh.flush()
                os.fsync(self.fh.fileno())
        except Exception as e:
            print("ReplayWriter write error:", e)

    def close(self):
        try:
            self.fh.close()
            # consolidate to replay.json
            final = os.path.join(self.out_dir, f"{self.run_id}_final.json")
            with open(self.tmp_path, 'r', encoding='utf-8') as r, open(final, 'w', encoding='utf-8') as w:
                lines = [json.loads(l) for l in r]
                json.dump({'meta':{'run_id':self.run_id,'ticks':len(lines)}, 'ticks':lines}, w, indent=2)
            return final
        except Exception as e:
            print("ReplayWriter close error:", e)
            return None
