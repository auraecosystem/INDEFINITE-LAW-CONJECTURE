"""Classical mechanics helpers. SI units unless explicitly stated."""
import math
G0=9.80665
def _nonnegative(name,x):
    x=float(x)
    if not math.isfinite(x) or x<0: raise ValueError(f"{name} must be finite and non-negative")
    return x
def kinetic_energy(mass_kg,velocity_m_s):
    m=_nonnegative("mass_kg",mass_kg); v=float(velocity_m_s)
    if not math.isfinite(v): raise ValueError("velocity must be finite")
    return .5*m*v*v
def potential_energy(mass_kg,height_m,gravity_m_s2=G0):
    m=_nonnegative("mass_kg",mass_kg); h=float(height_m); g=_nonnegative("gravity",gravity_m_s2)
    if not math.isfinite(h): raise ValueError("height must be finite")
    return m*g*h
def force(mass_kg,acceleration_m_s2):
    m=_nonnegative("mass_kg",mass_kg)
    if isinstance(acceleration_m_s2,(int,float)):
        a=float(acceleration_m_s2)
        if not math.isfinite(a): raise ValueError("acceleration must be finite")
        return m*a
    if not acceleration_m_s2 or any(not math.isfinite(float(v)) for v in acceleration_m_s2): raise ValueError("acceleration vector must be non-empty and finite")
    return [m*float(v) for v in acceleration_m_s2]
def vector_angle(a,b):
    if not a or len(a)!=len(b): raise ValueError("vectors must have equal non-zero dimensions")
    av=[float(x) for x in a]; bv=[float(x) for x in b]; na=math.sqrt(sum(x*x for x in av)); nb=math.sqrt(sum(x*x for x in bv))
    if na==0 or nb==0: raise ValueError("zero vector has no defined angle")
    c=sum(x*y for x,y in zip(av,bv))/(na*nb)
    return math.acos(max(-1,min(1,c)))
