"""Current P1 floor identity correction; historical R10.93 is NOT this spool.
No source geometry/criteria changed: actual seated22 uses floorR11.00.
"""
from primary_drum_contact112c import Cable as HistoricalRadiusCable,CP,TASK
class Cable(HistoricalRadiusCable):
 def __init__(self,n,label,offset=0.):
  super().__init__(n,label,offset);self.radius=11.0+.25
