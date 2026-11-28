"""Value-keyed bounded caches for same81b arc geometry, no physical changes.
Keep full float64 bytes; no rounding or relaxed contact/force thresholds.
"""
from functools import lru_cache
import numpy as np
import primary_material_projection81b as base

def install(m,t):
 terminal=t.terminal;closest=base.closest
 @lru_cache(maxsize=16)
 def term(key,n):return terminal(np.frombuffer(key,dtype=np.float64),n)
 t.terminal=lambda v,n:term(np.ascontiguousarray(v,dtype=np.float64).tobytes(),n)
 # Store referenced data with key to prevent identity reuse. Cache lasts only
 # one terminal state; constraints and Jacobian reuse the exact same query.
 current=[None,{}]
 def cached(data,ps):
  if current[0] is not data:current[0]=data;current[1]={}
  key=np.ascontiguousarray(ps,dtype=np.float64).tobytes()
  if key not in current[1]:current[1][key]=closest(data,ps)
  return current[1][key]
 base.closest=cached
 return m,t
