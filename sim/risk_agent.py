"""
Simple RiskAgent that picks a behavior per car each tick and persists a lightweight policy.
This is intentionally simple: stores visit counts and rewards, and chooses between 'push','normal','conserve'.
"""
import pickle, os, random
from collections import defaultdict

class RiskAgent:
    def __init__(self, path=None, seed=0):
        self.path = path or 'risk_agent.pkl'
        self.rng = random.Random(seed)
        # policy stores counts for actions per car
        self.policy = defaultdict(lambda: {'push':1,'normal':1,'conserve':1})
        # simple value estimates
        self.values = defaultdict(lambda: {'push':0.0,'normal':0.0,'conserve':0.0})

    def decide(self, car_id:str):
        # softmax-ish sample based on counts + some noise
        counts = self.policy[car_id]
        total = sum(counts.values())
        probs = {a: counts[a]/total for a in counts}
        r = self.rng.random()
        cum = 0.0
        for a,p in probs.items():
            cum += p
            if r<=cum:
                return a
        return 'normal'

    def update(self, car_id:str, action:str, reward:float):
        self.policy[car_id][action] = self.policy[car_id].get(action,0) + 1
        self.values[car_id][action] = 0.9*self.values[car_id].get(action,0) + 0.1*reward

    def save(self):
        try:
            with open(self.path,'wb') as fh:
                pickle.dump({'policy':dict(self.policy),'values':dict(self.values)}, fh)
            return self.path
        except Exception as e:
            print("RiskAgent save error:", e)
            return None

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path,'rb') as fh:
                    data = pickle.load(fh)
                    self.policy.update(data.get('policy',{}))
                    self.values.update(data.get('values',{}))
                    return True
            except Exception as e:
                print("RiskAgent load error:", e)
        return False
