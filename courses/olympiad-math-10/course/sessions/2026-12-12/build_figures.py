"""Construct the ten Euclidean diagrams, keeping labels legible in print."""
from cmath import exp
from html import escape
from math import pi, sqrt
from pathlib import Path

OUT = Path(__file__).with_name('figures')
OUT.mkdir(exist_ok=True)
BLUE = '#245778'
GREY = '#80878c'


def cross(u, v):
    return (u.conjugate() * v).imag


def meet(a, b, c, d):
    return a + (b-a) * cross(c-a, d-c) / cross(b-a, d-c)


def foot(p, a, b):
    return a + (b-a) * ((p-a)/(b-a)).real


def center(a, b, c):
    u, v = (a+b)/2, (b+c)/2
    return meet(u, u+1j*(b-a), v, v+1j*(c-b))


def draw(n, pts, paths, rings, offsets=None, numbers=(), width=500, font=18, suffix=""):
    # Coordinates in the construction have the usual upward-pointing y axis.
    bounds = list(pts.values())
    for o, r in rings:
        bounds.extend((o-r-r*1j, o+r+r*1j))
    xmin, xmax = min(z.real for z in bounds), max(z.real for z in bounds)
    ymin, ymax = min(z.imag for z in bounds), max(z.imag for z in bounds)
    k = (width-46)/(xmax-xmin)
    top = max(23, font+5)
    height = (ymax-ymin)*k + top + 23

    def xy(z):
        return 23+(z.real-xmin)*k, top+(ymax-z.imag)*k

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height:.2f}" viewBox="0 0 {width} {height:.2f}">']
    for o, r in rings:
        x, y = xy(o)
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r*k:.2f}" fill="none" stroke="{GREY}" stroke-width="1.65"/>')
    for names, color in paths:
        coords = ' '.join('%.2f,%.2f' % xy(pts[key]) for key in names)
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="1.7"/>')
    for name, z in pts.items():
        x, y = xy(z)
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.5" fill="#202020"/>')
        dx, dy = (offsets or {}).get(name, (0,-8))
        numbers = (*numbers, (z, name, dx, dy))
    for z, label, dx, dy in numbers:
        x, y = xy(z)
        parts.append(f'<text x="{x+dx:.2f}" y="{y+dy:.2f}" text-anchor="middle" font-family="Liberation Serif,serif" font-style="italic" font-size="{font}" fill="#151515" stroke="white" stroke-width="3" paint-order="stroke">{escape(label)}</text>')
    (OUT / f'{n:02}{suffix}.svg').write_text('\n'.join(parts + ['</svg>\n']))


def paths(outlines, highlights=''):
    return ([(s, '#252525') for s in outlines.split()] +
            [(s, BLUE) for s in highlights.split()])


# 1. APQ is isosceles, with AQ=PQ=56. Build A from its two distances.
P, B, Q = 0j, 31+0j, 56+0j
ap = 56*31/25
x = ap**2/112
A = x - sqrt(ap**2-x**2)*1j
O, I = center(A,P,B), center(A,B,Q)
C = meet(P,P+1j*(P-O),Q,Q+1j*(Q-I))
assert abs(abs(O-I)-abs(Q-I)) < 1e-8 and abs(cross(C-B,A-B)) < 1e-8
main_points = dict(P=P,B=B,Q=Q,A=A,O=O,C=C)
rings = [(O,abs(P-O)),(I,abs(Q-I))]
labels = dict(P=(-11,-5),B=(9,-6),Q=(12,-4),A=(4,18),O=(-10,12))
lengths = [(0.5*(P+B),'31',0,20),(0.5*(B+Q),'25',0,20)]
draw(1,main_points,paths('PCQ PQ CA PA','AQ QO'),rings,labels,lengths)
draw(1,main_points,paths('PCQ PQ CA PA','AQ OA OB'),rings,labels,lengths,suffix='-extra')
small_labels = dict(P=(-16,-5),B=(13,-8),Q=(18,-4),A=(4,28),O=(-17,13),C=(0,-5))
draw(1,main_points,paths('PCQ PQ CA PA'),rings,small_labels,
     [(0.5*(P+B),'31',0,29),(0.5*(B+Q),'25',0,29)],font=34,suffix='-student')
J=center(A,P,Q); T=2*foot(J,A,B)-A
assert abs(abs(A-B)*abs(B-T)-31*25)<1e-8
draw(1,dict(A=A,P=P,Q=Q,B=B,T=T),paths('APQA PQ','AT QT'),
     [(J,abs(J-A))],dict(B=(12,16),P=(-12,-5),Q=(12,-5),T=(1,-8),A=(4,18)),suffix='-chords')

# 2. S is the foot from O to AP.
O=0j; A=-.72+sqrt(1-.72**2)*1j; B=-.60-.80j; C=.60-.80j
P=meet(B,B+1j*B,C,C+1j*C); S=foot(O,A,P)
draw(2,dict(A=A,B=B,C=C,O=O,P=P,S=S),paths('ABCA BPC','AP OS OB OC'),[(O,1),((O+P)/2,abs(P)/2),((A+O)/2,abs(A)/2)],dict(B=(-10,12),C=(10,12),S=(-8,-4),P=(8,13),O=(11,-3)))

V=(A+P)/2; U=(O+A)/2; W=(O+P)/2
draw(2,dict(A=A,P=P,O=O,S=S,V=V,U=U,W=W),paths('OA OP AP','OS UW'),[(U,abs(A-O)/2),(W,abs(P-O)/2)],dict(A=(-9,-6),P=(7,16),S=(-12,-4),V=(9,13),U=(11,-4),W=(11,7)),suffix='-extra')

# 3. The second point on CB satisfies CQ * CB = CM squared.
A=0j; C=4+0j; M=2+0j; P=3+0j; B=1+3j; Q=C+4/(B-C).conjugate()
draw(3,dict(A=A,B=B,C=C,M=M,P=P,Q=Q),paths('ABCA BP','BM MQ QP'),[(center(A,B,P),abs(A-center(A,B,P)))],dict(A=(-8,12),M=(0,17),P=(3,17),C=(9,12),Q=(10,2)))

X=C+2*(Q-C)
draw(3,dict(A=A,B=B,C=C,M=M,P=P,Q=Q,X=X),paths('ABCA BM QP','AX XM MQ'),[(center(A,B,P),abs(A-center(A,B,P))),(center(A,B,M),abs(A-center(A,B,M)))],dict(A=(-9,13),M=(0,17),P=(3,17),C=(10,12),Q=(12,6),X=(12,-1)),suffix='-extra')

# 4. Use a unit circle and two symmetric tangent lines.
I=0j; A=-2-1j; D=2-1j
# The left tangent through A has direction (3,4).
B=A+(3+4j)*.55; C=-B.conjugate()
J=center(B,I,C); E=2*foot(J,A,B)-B
draw(4,dict(A=A,B=B,C=C,D=D,I=I,E=E),paths('ABCDA IB IC','CE'),[(I,1),(J,abs(I-J))],dict(A=(-5,16),D=(5,16),B=(-8,-4),C=(8,-4),I=(11,0),E=(-10,5)))

T=foot(I,A,B); U=foot(I,C,E)
assert abs(abs(I-T)-abs(I-U)) < 1e-8
draw(4,dict(A=A,B=B,C=C,D=D,I=I,E=E,T=T,U=U),paths('ABCDA EB EC IB IC','EI IT IU'),[(I,1),(J,abs(I-J))],dict(A=(-5,16),D=(5,16),B=(-8,-6),C=(9,-4),I=(12,7),E=(-10,0),T=(-13,5),U=(0,-9)),suffix='-extra')

# 5. Pick angle B=45 degrees so EF actually bisects the area.
B=0j; A=4.8+0j; C=4*exp(1j*pi/4)
O=center(A,B,C); J=center(A,O,C); E=2*foot(J,A,B)-A; F=2*foot(J,C,B)-C
draw(5,dict(A=A,B=B,C=C,O=O,E=E,F=F),paths('ABCA OA OC','EF EC FA'),[(J,abs(A-J))],dict(A=(10,6),B=(-8,13),C=(3,-8),E=(0,17),F=(-11,-2),O=(10,-4)))

# 6. Tangency points of a unit circle viewed from P=(-2,0).
P=-2+0j; B=-.5+sqrt(.75)*1j; D=B.conjugate()
u=(1+.20j)/abs(1+.20j); K=foot(0j,P,P+u)
A=K-u*sqrt(1-abs(K)**2); C=K+u*sqrt(1-abs(K)**2)
T=(A+3*C)/4; U=meet(T,T+1j,B,C); V=meet(T,T+1j,D,C)
draw(6,dict(P=P,A=A,B=B,C=C,D=D,T=T,U=U,V=V),paths('PB DP PC ABC ADC','BD UV'),[(0j,1)],dict(A=(-10,-5),B=(-5,-8),C=(9,4),D=(-7,15),T=(-9,-6),U=(7,-8),V=(6,16)))

# 7. E is equidistant from both bases and CD.
A=0j; B=4j; C=5+4j; D=8+0j; M=(A+B)/2; N=(C+D)/2; E=N-abs(C-D)/2
J=center(A,B,E)
draw(7,dict(A=A,B=B,C=C,D=D,M=M,N=N,E=E),paths('ABCDA CE ED','MN'),[(J,abs(A-J)),(N,abs(C-N))],dict(A=(-6,14),B=(-6,-5),C=(4,-9),D=(8,13),M=(-11,3),N=(9,-5),E=(-6,17)))

U=foot(E,A,D); V=foot(E,B,C); T=foot(E,C,D); r=abs(E-U)
def inverse(z):
    return E+r*r/(z-E).conjugate()
X,Y,F,G=map(inverse,(A,B,C,D))
assert abs(F-(V+T)/2)<1e-8 and abs(G-(U+T)/2)<1e-8
draw(7,dict(A=A,B=B,C=C,D=D,E=E,U=U,V=V,T=T,X=X,Y=Y,F=F,G=G),paths('ABCDA UV VT TU','XY FG'),[(E,r)],dict(A=(-8,13),B=(-8,-6),C=(7,-6),D=(8,13),E=(-9,8),U=(-4,17),V=(0,-8),T=(12,6),X=(-12,10),Y=(-12,-4),F=(8,-6),G=(10,11)),suffix='-extra')

# 8. Right angles at A and C, with projections of B and D at one and two thirds.
A=0j; C=3+0j; B=1+2j; D=2-1j
K=(A+B)/2; L=(B+C)/2; M=(C+D)/2; N=(D+A)/2
draw(8,dict(A=A,B=B,C=C,D=D,K=K,L=L,M=M,N=N),paths('ABCDA AC','KL LD BN NM'),[((D+K)/2,abs(D-K)/2),((B+M)/2,abs(B-M)/2)],dict(A=(-12,3),B=(-6,-8),C=(11,4),D=(1,17),K=(-12,1),L=(11,-4),N=(-12,6),M=(9,11)))

O=(B+D)/2; T=(A+C)/2
assert abs((D-L)+(B-N)-(O-T))<1e-8
draw(8,dict(A=A,B=B,C=C,D=D,K=K,L=L,M=M,N=N,O=O,T=T),paths('ABCDA AC BD KL NM','LD NB TO'),[(O,abs(O-B))],dict(A=(-10,2),B=(-5,-7),C=(11,4),D=(1,16),K=(-10,0),L=(9,-4),N=(-10,7),M=(9,12),O=(10,-2),T=(7,17)),suffix='-extra')

# 9. The two perpendiculars define the opposite end of diameter OS.
A=-5+0j; D=0j; C=3j; B=-3+3j; O=meet(A,C,B,D)
S=meet(C,C+1j*(A-C),D,D+1j*(B-D))
draw(9,dict(A=A,B=B,C=C,D=D,O=O,S=S),paths('ABCDA AC BD','SC SD SA SB'),[((O+S)/2,abs(O-S)/2)],dict(A=(-8,13),B=(-5,-7),C=(7,-7),D=(1,17),O=(-11,2),S=(10,0)))

X=foot(S,C,D)
draw(9,dict(A=A,B=B,C=C,D=D,O=O,S=S,X=X),paths('ABCDA AC BD SA SB','SC SX SD'),[((O+S)/2,abs(O-S)/2)],dict(A=(-8,12),B=(-7,-7),C=(7,-7),D=(0,17),O=(-10,1),S=(10,2),X=(-10,2)),suffix='-extra')

# 10. The chord is horizontal at half the height of H.
A=-4+0j; D=0j; C=4.6+0j; B=4.8j; H=1j*(-A.real*C.real/B.imag)
M=(A+H)/2; J=(B+C)/2; t=H.imag/2
dx=sqrt(abs(B-C)**2/4-(t-J.imag)**2); P=J.real-dx+1j*t; Q=J.real+dx+1j*t
assert abs(abs(M-A)**2-abs(M-P)*abs(M-Q)) < 1e-8 and M.real < P.real < Q.real
draw(10,dict(A=A,B=B,C=C,D=D,H=H,M=M,P=P,Q=Q),paths('ABCA BD AH MQ','MD AP AQ BP BQ'),[(J,abs(B-C)/2)],dict(A=(-6,15),B=(-6,-7),C=(7,14),D=(-5,17),H=(11,4),M=(-10,-4),P=(1,-10),Q=(9,-3)))

K=(H+D)/2
assert abs(abs(A-P)*abs(C-P)-abs(A-Q)*abs(C-Q))<1e-8
draw(10,dict(A=A,B=B,C=C,D=D,H=H,M=M,K=K,P=P,Q=Q),paths('ABCA BD MQ MD AH BP BQ','AP AQ PC QC PH QH'),[(J,abs(B-C)/2),(M,abs(M-A))],dict(A=(-8,15),B=(-5,-6),C=(7,15),D=(0,16),H=(10,3),M=(-10,-5),K=(10,15),P=(0,-10),Q=(10,-1)),suffix='-extra')
