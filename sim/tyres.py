"""Tyre degradation model for the race-sim prototype.

Features:
- Supports compounds: soft, medium, hard
- Wear increases per tick depending on load and action ('push' increases wear)
- Grip derived from remaining life; affects speed and crash probability
- Simple pitstop logic to change tyres and apply pit time penalty (ticks)
"""
import math, random
from dataclasses import dataclass, field

@dataclass
class Tyre:
    compound: str = 'medium'  # 'soft', 'medium', 'hard'
    wear: float = 0.0         # 0.0 (new) to 1.0 (worn out)
    age_ticks: int = 0
    in_pit: bool = False
    pit_remaining: int = 0

    # internal params per compound
    COMPOUND_PARAMS = {
        'soft':  {'base_grip': 1.00, 'wear_rate': 0.0018, 'durability': 220},
        'medium':{'base_grip': 0.96, 'wear_rate': 0.0012, 'durability': 320},
        'hard':  {'base_grip': 0.92, 'wear_rate': 0.0009, 'durability': 420},
    }

    def step(self, action='normal', load_factor=1.0, rng=None):
        """Advance tyre by one tick. action can be 'push', 'normal', 'conserve'.
        load_factor scales wear (higher on heavy lateral/long straights). rng optional for stochastic spikes.
        """
        params = self.COMPOUND_PARAMS.get(self.compound, self.COMPOUND_PARAMS['medium'])
        base_wear = params['wear_rate'] * load_factor
        # action increases wear when pushing, reduces when conserving
        action_mod = 1.4 if action=='push' else 0.9 if action=='conserve' else 1.0
        # small random wear noise to avoid perfect determinism (seeded RNG must be passed to control)
        noise = (rng.random()*0.0006 - 0.0003) if rng else 0.0
        delta = max(0.0, base_wear * action_mod + noise)
        self.wear = min(1.0, self.wear + delta)
        self.age_ticks += 1
        # if in pit, count down pit time
        if self.in_pit and self.pit_remaining>0:
            self.pit_remaining -= 1
            if self.pit_remaining<=0:
                self.in_pit = False
        return delta

    def grip(self):
        """Return current grip multiplier (0..1.2 roughly). Lower as wear increases."""
        params = self.COMPOUND_PARAMS.get(self.compound, self.COMPOUND_PARAMS['medium'])
        base = params['base_grip']
        # grip reduction is non-linear with wear (quadratic-ish)
        grip = base * (1.0 - 0.9 * (self.wear**1.6))
        # clamp
        return max(0.35, grip)

    def needs_pit(self, threshold=0.7):
        return self.wear >= threshold and not self.in_pit

    def pit(self, compound='medium', pit_ticks=20):
        """Perform a pitstop: change compound, reset wear partially and apply pit time penalty."""
        self.compound = compound
        # reset wear to a baseline (simulate new tyre but not 0 due to fitting)
        self.wear = 0.03
        self.age_ticks = 0
        self.in_pit = True
        self.pit_remaining = pit_ticks

    def remaining_life_estimate(self):
        """Rough ticks left before hitting wear=1.0 based on current wear increment rate."""
        # naive: estimate using default wear_rate
        params = self.COMPOUND_PARAMS.get(self.compound)
        if not params: return 0
        if self.wear>=1.0: return 0
        # approximated simple linear remaining
        avg_rate = params['wear_rate']
        return int((1.0 - self.wear) / max(1e-6, avg_rate))
