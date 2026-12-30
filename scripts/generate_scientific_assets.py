"""Original, self-contained vector illustrations for the scientific edition."""
from pathlib import Path
from math import sin, cos, pi, radians, tan, sqrt
from random import Random
from html import escape
ROOT=Path(__file__).resolve().parents[1]/"assets/science"
C="#22d3ee"; I="#818cf8"; W="#e2e8f0"; M="#94a3b8"; B="#080e1b"; G="#34d399"
def line(x,y,X,Y,c=C,o=1,w=1.5): return f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{X:.2f}" y2="{Y:.2f}" stroke="{c}" stroke-opacity="{o}" stroke-width="{w}"/>'
def circle(x,y,r,c=C,fill="none",o=1): return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" stroke="{c}" fill="{fill}" opacity="{o}"/>'
def rect(x,y,w,h,fill="none",stroke=C,r=0): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'
def txt(x,y,s,size=12,c=W,anchor="start",weight=400): return f'<text x="{x}" y="{y}" font-family="system-ui, sans-serif" font-size="{size}" fill="{c}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(s))}</text>'
def path(points,c=C,w=1.4,o=1,fill="none"):
    return f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in points)}" fill="{fill}" stroke="{c}" stroke-width="{w}" opacity="{o}" stroke-linejoin="round"/>'
def grid(x=22,y=60,w=356,h=143,s=20):
    return ''.join(line(a,y,a,y+h,"#24374d",.5,.6) for a in range(x,x+w+1,s))+''.join(line(x,a,x+w,a,"#24374d",.5,.6) for a in range(y,y+h+1,s))
def svg(name,title,subtitle,body,w=400,h=250,category="SCIENTIFIC LAB",footer=""):
    p=ROOT/(name+".svg"); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title><desc>{escape(subtitle)}</desc><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#111c30"/><stop offset="1" stop-color="{B}"/></linearGradient><linearGradient id="accent"><stop stop-color="{C}"/><stop offset="1" stop-color="{I}"/></linearGradient></defs><rect width="{w}" height="{h}" rx="14" fill="url(#bg)" stroke="#2c425d"/><path d="M15 1 H{w-15}" stroke="url(#accent)" stroke-width="2"/>{txt(18,22,category,10,M,weight=700)}{txt(18,44,title,18,W,weight=700)}{body}{txt(18,h-13,subtitle,11,M)}<circle cx="{w-20}" cy="20" r="3" fill="{C}" opacity=".65"><animate attributeName="opacity" values=".35;1;.35" dur="4s" repeatCount="indefinite"/></circle>{footer}</svg>''')
def project(p,cx=200,cy=135,scale=54):
    x,y,z=p; return (cx+scale*(.866*x-.866*y),cy+scale*(.37*x+.37*y-z))
def wire(vertices,edges,cx=200,cy=135,scale=54):
    pts=[project(p,cx,cy,scale) for p in vertices]
    return ''.join(line(*pts[a],*pts[b],C,.85,1.5) for a,b in edges)+''.join(circle(*p,2.4,I,I) for p in pts)
def cube(cx=200,cy=135,scale=48):
    v=[(x,y,z) for x in [-1,1] for y in [-1,1] for z in [-1,1]]
    e=[(i,j) for i in range(8) for j in range(i+1,8) if sum(a!=b for a,b in zip(v[i],v[j]))==1]
    return wire(v,e,cx,cy,scale)
# Wide original identity banner
w=1000; h=310
rng=Random(73)
stars=''.join(circle(rng.randrange(520,978),rng.randrange(25,278),rng.choice([1,1,2]),I,I,.35) for _ in range(90))
orbits=''.join(f'<ellipse cx="758" cy="153" rx="{r}" ry="{r*.43}" transform="rotate({a} 758 153)" fill="none" stroke="{C if a==0 else I}" opacity=".46" stroke-width="1.2"/>' for a,r in [(0,180),(55,165),(-55,165)])
hero=stars+orbits+cube(758,151,49)+f'<g><circle cx="938" cy="153" r="5" fill="{C}"/><animateTransform attributeName="transform" type="rotate" from="0 758 153" to="360 758 153" dur="18s" repeatCount="indefinite"/></g>'
hero+=txt(48,91,"SWARN SAH",49,W,weight=750)+txt(50,129,"Computational Intelligence",26,C,weight=650)+txt(50,163,"& Engineering",26,W,weight=650)+line(50,185,470,185,I,.8,2)+txt(50,213,"AI  /  MATHEMATICS  /  SOFTWARE  /  CLOUD",14,M,weight=600)+txt(50,241,"Geometry, architecture and experimental games",15,M)
svg("hero","Computational systems","@sswarn  •  Personal engineering portfolio",hero,w,h,"SWARN / SCIENTIFIC EDITION")
svg("footer","Design. Compute. Build.","SWARN SAH  /  SCIENTIFIC EDITION",''.join(line(20+i*22,70,40+i*22,70+22*sin(i*.6),I,.5,1.5) for i in range(43))+txt(500,99,"Curiosity into code. Code into practical systems.",18,W,"middle"),1000,137,"CONNECT  /  COLLABORATE  /  INNOVATE")
# Mathematical charts, product domain discontinuities are never joined.
def graph(fn,xmin=-pi,xmax=pi,ymin=-2,ymax=2,color=C):
    x0,y0,x1,y1=35,66,376,206
    def coord(x,y):return (x0+(x-xmin)/(xmax-xmin)*(x1-x0),y1-(y-ymin)/(ymax-ymin)*(y1-y0))
    b=grid(35,66,341,140,20)
    if xmin<=0<=xmax:b+=line(*coord(0,ymin),*coord(0,ymax),M,.7)
    if ymin<=0<=ymax:b+=line(*coord(xmin,0),*coord(xmax,0),M,.7)
    pts=[]; prev=None
    for j in range(601):
        x=xmin+(xmax-xmin)*j/600
        try:y=fn(x)
        except (ZeroDivisionError,ValueError):y=1e9
        if ymin<=y<=ymax and (prev is None or abs(y-prev)<(ymax-ymin)*.5):
            pts.append(coord(x,y))
        else:
            if len(pts)>1:b+=path(pts,color,2)
            pts=[coord(x,y)] if ymin<=y<=ymax else []
        prev=y
    if len(pts)>1:b+=path(pts,color,2)
    return b+txt(35,222,f"{xmin:.2f}",10,M)+txt(205,222,"0",10,M,"middle")+txt(376,222,f"{xmax:.2f}",10,M,"end")
for name,title,sub,fn in [
("sin","Sine","y = sin(x)  •  radians",sin),("cos","Cosine","y = cos(x)  •  radians",cos),("tan","Tangent","y = tan(x)  •  discontinuous",tan),("cot","Cotangent","y = cos(x) / sin(x)",lambda x:cos(x)/sin(x)),("sec","Secant","y = 1 / cos(x)",lambda x:1/cos(x)),("csc","Cosecant","y = 1 / sin(x)",lambda x:1/sin(x))]:
    svg("math/"+name,title,sub,graph(fn),category="TRIGONOMETRY")
u=circle(200,133,68,C)+line(112,133,285,133,M)+line(200,53,200,211,M)
a=.83; px=200+68*cos(a);py=133-68*sin(a)
u+=line(200,133,px,py,I,1,2)+line(px,py,px,133,G)+line(200,133,px,133,C,1,2)+circle(px,py,4,C,C)+txt(px+8,py-4,"(cos θ, sin θ)",12,W)+txt(204,151,"θ",13,W)+txt(235,151,"cos θ",10,C)+txt(px+5,(py+133)/2,"sin θ",10,G)
svg("math/unit-circle","Unit circle","x² + y² = 1",u,category="TRIGONOMETRY")
svg("math/algebra","Polynomial algebra","y = x² − 1  •  roots ±1",graph(lambda x:x*x-1,-2,2,-2,3),category="ALGEBRA")
b=graph(lambda x:x*x,-2,2,-1,4)+line(205.5,206,376,94,I,1,2)+txt(265,76,"f′(1) = 2",13,I)
svg("math/calculus","Differential calculus","Tangent to f(x) = x² at x = 1",b,category="CALCULUS")
b=grid(); b+=path([(65,173),(132,173),(132,104),(65,104),(65,173)],C,2,1,"#14334b")+path([(206,187),(306,172),(339,80),(239,95),(206,187)],I,2,1,"#262d53")+txt(99,194,"original",12,M,"middle")+txt(275,207,"transformed",12,M,"middle")+line(149,133,195,133,G,1,2)
svg("math/matrices","Linear transformations","Illustration of a 2D linear map",b,category="LINEAR ALGEBRA")
svg("math/probability","Probability density","Standard normal N(0, 1)",graph(lambda x:__import__('math').exp(-x*x/2)/sqrt(2*pi),-4,4,-.05,.45),category="STATISTICS")
svg("math/vectors","Vector geometry","a + b = resultant",grid()+line(88,184,231,158,C,1,2.5)+line(231,158,304,76,I,1,2.5)+line(88,184,304,76,G,1,2.5)+txt(153,181,"a",13,C)+txt(281,133,"b",13,I)+txt(174,121,"a + b",14,G),category="LINEAR ALGEBRA")
# AI diagrams
def nodes(layers):
    pts=[[(62+i*92,135+(j-(n-1)/2)*29) for j in range(n)] for i,n in enumerate(layers)]
    b=''.join(line(*p,*q,I,.4,.8) for i in range(len(pts)-1) for p in pts[i] for q in pts[i+1])
    return b+''.join(circle(*p,7,C,"#10425a")+circle(*p,2.5,C,C) for layer in pts for p in layer)
svg("ai/neural","Neural network","Input → hidden representations → output",grid()+nodes([4,5,4,3])+f'<circle r="3.5" fill="{G}"><animateMotion path="M62 120 L154 135 L246 120 L338 135" dur="4s" repeatCount="indefinite"/></circle>',category="MACHINE LEARNING")
b=grid()
for i in range(-6,7):
    b+=path([project((i/3,j/3,.18*((i/3)**2+(j/3)**2)),200,152,34) for j in range(-6,7)],C,1,.65)
    b+=path([project((j/3,i/3,.18*((i/3)**2+(j/3)**2)),200,152,34) for j in range(-6,7)],I,1,.6)
b+=circle(200,152,4,G,G)
svg("ai/optimisation","Loss landscape","Illustrative convex surface and minimum",b,category="OPTIMISATION")
b=grid()
for i,t in enumerate(["data","learn","predict","output"]):
    x=35+i*90; b+=rect(x,89,65,28,"#142a44",C,5)+txt(x+32,107,t,11,W,"middle")
    for j in range(4):
        b+=line(x+32,117,68+j*90,177,I,.2+.13*((i+j)%4),1)
    b+=rect(x,177,65,22,"#252444",I,3)
svg("ai/attention","Transformer attention","Token interaction pattern • conceptual",b,category="GENERATIVE AI")
b=grid()+rect(64,74,272,122,"#102b3e",M)+circle(160,133,39,I,"#263b6a")+rect(109,86,102,94,"none",C)+txt(112,81,"object A",11,C)+rect(235,104,66,72,"#183c4a",G,2)+txt(233,99,"object B",11,G)
svg("ai/vision","Computer vision","Synthetic detection illustration",b,category="PERCEPTION")
b=grid()
for x,y,t in [(200,76,"PLAN"),(310,130,"TOOLS"),(200,190,"VERIFY"),(90,130,"INPUT")]:
    b+=line(200,132,x,y,I,.7,2)+circle(x,y,25,C,"#12334a")+txt(x,y+4,t,10,W,"middle",600)
b+=circle(200,132,28,I,"#28274f")+txt(200,136,"AGENT",12,W,"middle",700)
svg("ai/agent","Agent orchestration","Plan, act, verify and respond",b,category="AGENTIC AI")
b=grid()+line(80,187,310,187,M)+rect(154,175,70,12,"#293d57",I)+line(190,176,167,123,C,1,11)+line(167,123,247,91,I,1,10)+line(247,91,282,145,C,1,8)
for x,y in [(190,176),(167,123),(247,91),(282,145)]:b+=circle(x,y,7,W,B)
svg("ai/robotics","Robot kinematics","Linked joints and end effector",b,category="ROBOTICS")
# Geometry
svg("geometry/cube","Isometric cube","Orthographic-style projection",grid()+cube(200,133,43),category="SOLID GEOMETRY")
v=[(1,1,1),(-1,-1,1),(-1,1,-1),(1,-1,-1)]
svg("geometry/tetrahedron","Tetrahedron","Four vertices • six edges",grid()+wire(v,[(i,j) for i in range(4) for j in range(i+1,4)],200,138,47),category="SOLID GEOMETRY")
v=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
svg("geometry/octahedron","Octahedron","Six vertices • eight triangular faces",grid()+wire(v,[(i,j) for i in range(6) for j in range(i+1,6) if i//2!=j//2],200,135,69),category="SOLID GEOMETRY")
def torus(u,v):return ((1.5+.48*cos(v))*cos(u),(1.5+.48*cos(v))*sin(u),.48*sin(v))
def surface(fn,nu=24,nv=12,scale=42):
    b=grid()
    for i in range(nu):
        b+=path([project(fn(i*2*pi/nu,j*2*pi/48),200,134,scale) for j in range(49)],C,1,.65)
    for j in range(nv):
        b+=path([project(fn(i*2*pi/72,j*2*pi/nv),200,134,scale) for i in range(73)],I,1,.6)
    return b
svg("geometry/torus","Torus","Parametric surface",surface(torus),category="TOPOLOGY")
def mob(u,v):
    t=(v/pi-1)*.45
    return ((1.45+t*cos(u/2))*cos(u),(1.45+t*cos(u/2))*sin(u),t*sin(u/2))
b=grid()
for j in range(9):
    b+=path([project(mob(i*2*pi/96,j*2*pi/8),200,134,44) for i in range(97)],I,1,.7)
for i in range(24):b+=path([project(mob(i*2*pi/24,j*2*pi/12),200,134,44) for j in range(13)],C,1,.7)
svg("geometry/mobius","Möbius strip","One-sided band • half twist",b,category="TOPOLOGY")
b=grid()+cube(200,138,47)+cube(200,138,25)
for x in [-1,1]:
    for y in [-1,1]:
        for z in [-1,1]:b+=line(*project((x,y,z),200,138,47),*project((x,y,z),200,138,25),I,.65)
svg("geometry/hypercube","Hypercube projection","Nested-cube projection of 4D connectivity",b,category="HIGHER DIMENSIONS")
def fract(a,b,c,d):
    if not d:return path([a,b,c,a],C,1)
    mid=lambda x,y:((x[0]+y[0])/2,(x[1]+y[1])/2)
    ab=mid(a,b);bc=mid(b,c);ca=mid(c,a)
    return fract(a,ab,ca,d-1)+fract(ab,b,bc,d-1)+fract(ca,bc,c,d-1)
svg("geometry/fractal","Sierpiński triangle","Recursive self-similarity",grid()+fract((200,66),(111,205),(289,205),4),category="FRACTAL GEOMETRY")
def helix(t):return (cos(t),sin(t),t/(2*pi)-1)
svg("geometry/helix","Spatial helix","Parametric curve in three dimensions",grid()+path([project(helix(i/20),200,133,49) for i in range(252)],C,2),category="PARAMETRIC GEOMETRY")
# Architectural studies
def plan():
    b=grid()+rect(65,76,270,122,"#101e33",C,1)
    for l in [(195,76,195,130),(195,153,195,198),(65,133,123,133),(147,133,195,133),(195,151,244,151),(266,151,335,151)]: b+=line(*l,W,1,3)
    b+=rect(78,86,39,32,"#183b4d",I)+rect(212,85,36,43,"#183b4d",I)+rect(285,87,37,26,"#183b4d",I)
    for x,y,s in [(136,110,"LIVING"),(130,170,"KITCHEN"),(278,125,"BEDROOM"),(268,177,"BATH / ENTRY")]:b+=txt(x,y,s,10,M,"middle")
    return b
svg("architecture/floorplan","Residential floor plan","Concept layout • not to scale",plan(),category="ARCHITECTURAL DESIGN")
def house(cx=200,cy=151,s=48):
    v=[(-1.4,-1,0),(1.4,-1,0),(1.4,1,0),(-1.4,1,0),(-1.4,-1,1),(1.4,-1,1),(1.4,1,1),(-1.4,1,1),(-1.4,0,1.65),(1.4,0,1.65)]
    p=[project(x,cx,cy,s) for x in v]
    b=''
    for inds,f in [([0,1,5,4,0],"#112c43"),([1,2,6,5,1],"#253852"),([4,5,9,8,4],"#234360"),([8,9,6,7,8],"#354160")]: b+=path([p[i] for i in inds],C,1.5,1,f)
    b+=wire(v,[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7),(4,8),(7,8),(5,9),(6,9),(8,9)],cx,cy,s)
    return b
svg("architecture/house","3D house concept","Isometric massing and pitched roof",grid()+house(),category="ARCHITECTURAL DESIGN")
b=grid()+path([(78,190),(78,119),(200,67),(322,119),(322,190),(78,190)],C,2,1,"#162c43")+rect(180,140,40,50,"#263856",I)+rect(101,135,50,31,"#223e55",I)+rect(249,135,50,31,"#223e55",I)+line(65,203,335,203,M)+txt(200,218,"FRONT ELEVATION",11,M,"middle")
svg("architecture/elevation","Building elevation","Orthographic facade study",b,category="ARCHITECTURAL DESIGN")
b=grid()+house(200,201,35)+path([project(p,200,119,35) for p in [(-1.4,-1,0),(1.4,-1,0),(1.4,1,0),(-1.4,1,0),(-1.4,-1,0)]],I,2,1,"#263450")
for p in [(-1.4,-1,0),(1.4,1,0)]:b+=line(*project(p,200,119,35),*project(p,200,201,35),M,.6)
svg("architecture/exploded","Exploded assembly","Separated roof / envelope / base study",b,category="ARCHITECTURAL DESIGN")
b=grid()
for x in [-1,0,1]:
    for y in [-1,0,1]:b+=line(*project((x,y,0),200,170,50),*project((x,y,1.5),200,170,50),C,.9,2)
for z in [0,.75,1.5]:
    for x in [-1,0,1]:b+=line(*project((x,-1,z),200,170,50),*project((x,1,z),200,170,50),I,.8)
    for y in [-1,0,1]:b+=line(*project((-1,y,z),200,170,50),*project((1,y,z),200,170,50),I,.8)
svg("architecture/frame","Structural frame concept","Illustrative grid • no load calculations",b,category="ARCHITECTURAL DESIGN")
b=grid()+path([(46,184),(46,121),(196,63),(354,121),(354,184)],I,2)+path([(46,184),(196,216),(354,184),(196,126),(46,184)],C,1.5,1,"#16283e")+rect(78,140,94,32,"#25445c",I,4)+rect(230,142,73,34,"#23445c",C,3)+circle(202,182,19,I,"#282d4b")
svg("architecture/interior","Interior space","Conceptual furniture and circulation",b,category="ARCHITECTURAL DESIGN")
# Original game concepts: each unique board/visual, each marked status in README.
games=[
("grid-tactics","Grid tactics","Minimax opponent",True),("maze","Pathfinder","Maze traversal / BFS",True),("automata","Cellular life","Conway simulation",True),("hanoi","Tower logic","Recursive puzzle",True),("orbit","Orbit escape","Reaction and collision",True),("memory","Memory pairs","Pattern recall",True),("paddle","Pulse pong","Single-player rally",True),("merge","Number fusion","Adjacent equal tiles",True),("chess","Chess analysis","Strategic search concept",False),("trail","Light trail","Grid navigation concept",False),("twist","Twisty polyhedron","Spatial puzzle concept",False),("blocks","Shape packing","Spatial optimisation concept",False),("sudoku","Number constraints","Constraint solving concept",False),("racing","Vector racer","Track physics concept",False),("agent","Agent labyrinth","Autonomous navigation concept",False)]
def tiles(cols,rows,x,y,s,fn):
    return ''.join(rect(x+i*s,y+j*s,s-3,s-3,fn(i,j), "#25364e",3) for j in range(rows) for i in range(cols))
for idx,(slug,name,sub,playable) in enumerate(games):
    b=grid(); rng=Random(idx+19)
    if slug=="grid-tactics":
        b+=tiles(3,3,131,65,46,lambda i,j:"#172b42")
        for i,j,t in [(0,0,"X"),(1,1,"O"),(2,0,"X"),(1,2,"O")]:b+=txt(152+i*46,97+j*46,t,25,C if t=="X" else I,"middle",700)
    elif slug in ("maze","agent"):
        b+=tiles(12,6,74,71,21,lambda i,j:"#103a4b" if (i+j)%3 else "#30345c")
        b+=path([(85,82),(106,82),(106,124),(169,124),(169,166),(253,166),(253,103),(316,103)],G,3)
        b+=circle(85,82,5,C,C)+circle(316,103,5,I,I)
    elif slug=="automata":
        b+=tiles(16,8,72,68,16,lambda i,j:C if rng.random()<.24 else "#142438")
    elif slug=="hanoi":
        for x in [100,200,300]:b+=line(x,76,x,194,M,1,3)
        for k in range(5):b+=rect(100-(96-k*16)/2,178-k*15,96-k*16,13,[C,I,G,C,I][k],"none",3)
    elif slug=="orbit":
        for r in [29,53,77]:b+=circle(200,136,r,I)
        b+=circle(200,136,18,C,"#124050")+circle(156,106,8,I,I)+f'<g>{circle(277,136,7,C,C)}<animateTransform attributeName="transform" type="rotate" from="0 200 136" to="360 200 136" dur="7s" repeatCount="indefinite"/></g>'
    elif slug=="memory":
        b+=tiles(4,3,114,68,44,lambda i,j:"#254563" if (i+j)%3==0 else "#192942")
        for i,j,t in [(0,0,"◆"),(3,0,"◆"),(2,1,"●"),(0,2,"●")]:b+=txt(135+i*44,96+j*44,t,22,C,"middle")
    elif slug=="paddle":
        b+=rect(88,66,224,140,"none",I,8)+rect(100,86,8,45,C,C,3)+rect(292,142,8,45,I,I,3)+path([(108,108),(201,155),(289,126)],M,1,.6)+circle(201,155,6,G,G)
    elif slug=="merge":
        b+=tiles(4,4,128,64,37,lambda i,j:"#25384f")
        for i,j,n in [(0,0,2),(2,0,4),(1,1,8),(3,2,2),(1,3,16)]:b+=txt(145+i*37,88+j*37,n,16,C,"middle",700)
    elif slug=="chess":
        b+=tiles(8,8,128,64,18,lambda i,j:"#58667e" if (i+j)%2 else "#1d2b41")
        for j in [0,1,6,7]:
            for i in range(8):b+=circle(137+i*18,73+j*18,5,I if j<2 else C,I if j<2 else C)
    elif slug=="trail":
        b+=tiles(14,7,60,66,20,lambda i,j:"#18283c")+path([(70,76),(150,76),(150,156),(230,156),(230,116),(310,116)],C,5)+circle(310,116,6,G,G)
    elif slug=="twist":b+=cube(200,132,44)+cube(200,132,27)
    elif slug=="blocks":
        b+=tiles(8,8,128,62,18,lambda i,j:([C,I,G][(i+j)%3] if j>=5 or (i in [2,3,4] and j==3) else "#17283f"))
    elif slug=="sudoku":
        b+=tiles(9,9,128,59,16,lambda i,j:"#17283f")
        for j in range(9):
            for i in range(9):
                if rng.random()<.42:b+=txt(135+i*16,71+j*16,(i+3*(j%3)+j//3)%9+1,9,C,"middle")
    elif slug=="racing":b+=f'<ellipse cx="200" cy="137" rx="120" ry="65" fill="none" stroke="#213650" stroke-width="35"/><ellipse cx="200" cy="137" rx="120" ry="65" fill="none" stroke="{I}" stroke-dasharray="8 7"/>'+rect(306,133,22,10,C,C,4)
    svg("games/"+slug,name,sub,b,category="PLAYABLE IN WEB LAB" if playable else "DESIGN CONCEPT")
# All social assets are local, no service dependency.
for key,label in [("github","GitHub"),("linkedin","LinkedIn"),("email","Email"),("youtube","YouTube"),("facebook","Facebook"),("instagram","Instagram"),("tiktok","TikTok"),("x","X / Twitter")]:
    p=ROOT/"social"/(key+".svg");p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="165" height="42" viewBox="0 0 165 42"><title>{escape(label)}</title><rect x=".5" y=".5" width="164" height="41" rx="9" fill="#111c30" stroke="#344c68"/><circle cx="19" cy="21" r="5" fill="{C}"/>{txt(33,26,label,14,W,weight=650)}</svg>')
print(f"Generated {len(list(ROOT.rglob('*.svg')))} original scientific SVGs.")
