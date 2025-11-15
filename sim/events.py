"""
Simple EventEngine for the offline simulation.
Generates deterministic events (spins, crashes, safety_car) based on tick number and RNG seed.
"""
import random
from dataclasses import dataclass, asdict
from typing import List, Dict, Any

@dataclass
class Event:
    tick: int
    type: str
    car: str = None
    desc: str = ""

class EventEngine:
    def __init__(self, seed=0):
        self.seed = seed
        self.rng = random.Random(seed)
        self.active_safety = False

    def step(self, tick:int) -> List[Event]:
        events = []
        # deterministic: every 40 ticks there's a spin, sometimes a crash follows
        if tick % 40 == 0 and tick>0:
            car = chr(ord('A') + (tick//40) % 3)
            e = Event(tick=tick, type='spin', car=car, desc=f"Spin by {car} at tick {tick}")
            events.append(e)
            # small chance deterministic crash (if tick divisible by 80)
            if tick % 80 == 0:
                events.append(Event(tick=tick+2, type='crash', car=car, desc=f"Crash by {car}"))
        # deploy safety car around tick 60 for a span of 30 ticks deterministically
        if tick == 60:
            self.active_safety = True
            events.append(Event(tick=tick, type='safety_car', desc='Safety car deployed'))
        if self.active_safety and tick == 90:
            self.active_safety = False
            events.append(Event(tick=tick, type='safety_car_end', desc='Safety car withdrawn'))
        return events
