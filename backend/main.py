"""Main simulation integrated with Tyre degradation model.
Overwrites previous backend/main.py to add tyre logic, grip effects, crash increase, and pit handling.
"""
import time, json, os, math, random
from sim.events import EventEngine
from sim.replay_writer import ReplayWriter
from sim.risk_agent import RiskAgent
from sim.tyres import Tyre

OUT = os.path.join(os.path.dirname(__file__), 'analytics_output')

def generate_car_states(tick, cars):
    # positions depend on tyre grip slightly (slower when worn)
    w,h = 900,540
    cx,cy = w/2,h/2
    states = []
    for i,car in enumerate(cars):
        phase = (i*0.4)
        angle = (tick/200.0) * 6.28318 * 3 + phase
        # base radius reduced by grip to simulate speed loss on worn tyres
        grip = car['tyre'].grip() if hasattr(car,'tyre') else 1.0
        radius = (200 - i*20) * (0.95 + 0.05*grip)
        x = cx + radius * math.cos(angle)
        y = cy + (120 - i*10) * math.sin(angle)
        # speed impacted by grip: lower grip reduces speed
        base_speed = 180 + i*2 - (tick%30)
        speed = base_speed * (0.9 + 0.2*grip)
        states.append({'id': car['id'], 'x': x, 'y': y, 'speed': speed, 'grip': round(grip,3), 'wear': round(car['tyre'].wear,3)})
    return states

def run_sim(ticks=200, seed=0):
    print("Starting sim run w/ tyre model, ticks=", ticks)
    rng = random.Random(seed)
    ev = EventEngine(seed=seed)
    rw = ReplayWriter(OUT, run_id='run_demo', flush_every=25)
    ra = RiskAgent(path=os.path.join(OUT,'risk_agent.pkl'), seed=seed)
    ra.load()

    # initialize cars with tyres
    cars = []
    compounds = ['soft','medium','hard']
    for i in range(3):
        cars.append({'id': chr(ord('A')+i), 'tyre': Tyre(compound=compounds[i%3]), 'last_pit': -999})

    start = time.time()
    for t in range(ticks):
        # per-tick compute: step tyres based on last decision and random load factor
        events = ev.step(t)
        decisions = []
        for car in cars:
            # risk agent decision
            action = ra.decide(car['id'])
            # load factor: simulate cornering/heavy load with minor variation
            load = 1.0 + 0.05 * math.sin((t + ord(car['id'])) * 0.07)
            # step tyre with seeded RNG to keep deterministic across runs with same seed
            car['tyre'].step(action=action, load_factor=load, rng=rng)
            # pit logic: if tyre needs pit and it's been >15 ticks since last pit, perform pit with some deterministic chance
            if car['tyre'].needs_pit(threshold=0.72) and (t - car['last_pit'] > 15):
                # deterministic chance based on RNG but seed-controlled
                if rng.random() < 0.85:
                    car['tyre'].pit(compound='medium', pit_ticks=18)
                    car['last_pit'] = t
                    events.append(type('E',(object,),{'tick':t,'type':'pit','car':car['id'],'desc':'Pitstop (tyres)'}))
            # increased crash probability when grip low
            grip = car['tyre'].grip()
            if grip < 0.55:
                # deterministic check: lower grip raises chance of spin/crash
                if rng.random() < (0.02 + (0.55 - grip)*0.25):
                    # prefer spin, sometimes crash
                    if rng.random() < 0.6:
                        events.append(type('E',(object,),{'tick':t,'type':'spin','car':car['id'],'desc':'Grip-induced spin'}))
                    else:
                        events.append(type('E',(object,),{'tick':t,'type':'crash','car':car['id'],'desc':'Grip-induced crash'}))
            # reward shaping: negative if crash/spin
            reward = -1.0 if any(e for e in events if getattr(e,'car',None)==car['id'] and e.type in ('crash','spin')) else 0.1
            ra.update(car['id'], action, reward)
            decisions.append({'car':car['id'],'action':action,'reward':reward})
        # gather states and payload
        car_states = generate_car_states(t, cars)
        payload = {
            'tick': t,
            'time': time.time() - start,
            'cars': car_states,
            'events': [e.__dict__ for e in events],
            'decisions': decisions
        }
        rw.write_tick(payload)
        print(f"[tick {t}] cars={len(car_states)} events={len(events)}")
        time.sleep(0.01)
    final_path = rw.close()
    saved = ra.save()
    print("Run complete. replay:", final_path, "risk_agent:", saved)

if __name__=='__main__':
    run_sim(ticks=200, seed=1)
