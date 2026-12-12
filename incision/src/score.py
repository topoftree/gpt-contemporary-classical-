"""冰下有钟 II · 切口    /    INCISION
Eight panels of 31 seconds. A single missing downbeat at 124 seconds.
All onsets are in seconds. Fractional key numbers specify microtones.
"""
from engine import add, events, P, M, B, G, W, R, F, A
import random, math

# Three incisions in the full mix. All other rests keep the acoustic space alive.
# The width of the central incision is 2.36 seconds.
CUTS=[(1.156,1.67),(5.812,6.042),(6.202,6.467),(6.584,6.709),
      (11.75,12.74),(19.48,19.92),(23.82,23.976),(30.39,31.12),
      (40.26,40.88),(48.935,49.151),(49.47,49.815),(52.15,53.21),
      (60.99,61.06),(61.28,61.37),(61.53,61.72),(61.8,62.245),
      (75.004,75.115),(75.8,76.083),(78.08,78.712),(87.21,88.53),
      (100.71,101.22),(107.01,107.56),(116.42,116.77),
      (124,126.36),
      (147.73,148.34),(151.08,151.42),(153.79,155.21),
      (162.04,162.405),(167.68,168.13),(179.501,179.71),(184.27,185.21),
      (186.53,187.672),(192.788,193.29),(199.77,199.953),(200.11,200.257),
      (200.383,200.55),(202.049,202.91),(213.918,214.64),(215.97,217.13),
      (226.51,226.834),(240.318,241.51),(247.018,248)]
# The transitions have different functions: lost downbeat, break, ending.
SPLICES={124: .0035, 213.918: .0025, 247.018: .004}
SILENCES=[(a,b) for a,b in CUTS if a in SPLICES]
RELEASES=[(a,b) for a,b in CUTS if a not in SPLICES]
assert len(SILENCES)==3 and len(RELEASES)==39
CELL=(0,1,-5,6)
ATTACKS=(0,3,13,31)
# A twelve-note row rearranges the four-note cell. Its transpositions
# and rotations provide the interval material for the two fast panels.
ROW=(0,1,7,6, 11,5,4,10, 3,9,8,2)

def keybed(t,p,v=57,pan=0,rate=0,d=.23):
    add(t,'action',p,d,v,pan,col=rate,send=.44)
def pedal(t,v,down=True,rate=0):
    add(t,'pedal',35 if down else 60,.98 if down else .49,v,-.04,col=rate)
def br(t,p,d,v,pan=0,bend=-.67,c=.83):
    add(t,'bolt',p,d,v,pan,p+bend,c,.68)
def fog(t,p,end,d,v,pan=0,c=1):
    add(t,'cloud',p,d,v,pan,end,c)
def halo(t,p,end,d,v,pan=0,c=.42):
    add(t,'residue',p,d,v,pan,end,c)
def scratch(t,p,end,d,v,pan=0,c=1):
    add(t,'scrape',p,d,v,pan,end,c)
def reverse(arrive,p,d,v,pan):
    add(arrive-d,'reverse',p,d,v,pan)
def bunch(t,notes,v,d,rake=.006,pan=0):
    for j,key in enumerate(notes):
        P(t+j*rake,key,v*(.93 if j in (0,len(notes)-1) else .75),d,pan,send=.79)
def scatter(t,span,n,p,q,v,left=1):
    # A rake across the action. More contacts at the fast end.
    for j in range(n):
        u=j/(n-1)
        at=t+span*(1-(1-u)**1.61)
        pitch=p+(q-p)*u
        keybed(at,pitch,v*(.50+.58*u)*dice.uniform(.76,1.15),left*(u-.5)*1.66,
               -7+14*u+dice.uniform(-1.31,1.31),.091)
def crack(t,p,v,d=.43,side=1):
    bunch(t,[p,p+1,p+6,p+13,p+25],v,d,.005,-.13*side)
    br(t+.01,p+18.28,d*.91,v*.98,.53*side,2.1)
    keybed(t+.019,p+22,v,-.61*side,-6)
    G(t+.016,p+54.35,v*.74,d*2.15,.26*side)

def one():
    # 0  /  Torn attack. A shadow of the first piece with the middle
    # removed. No freely ringing bell until the final page.
    pedal(.19,55,False,-6)
    crack(.284,26,79,.75)
    scratch(.309,35,51,.924,76,-.14,-1)
    br(.486,79.51,.123,58,.58,1)
    br(.577,80.12,.098,42,-.64,1)
    br(.66,74.33,.093,73,.08,1)
    reverse(1.16,45,1.06,68,-.28)
    keybed(1.682,53,60,.78,-6)
    keybed(1.751,91,49,-.71,1)
    halo(1.84,75,74.62,3.91,45,.4,-.55)
    G(2.248,94.53,58,.78,-.66)
    F(2.348,75,2.98,55,-.35,46)
    M(3.52,37,56,.084,-.2)
    M(3.87,38.27,54,.074,.15)
    br(4.06,44,.21,67,-.46,-3)
    fog(4.27,39,64,1.64,69,.18)
    bunch(5.61,[50,51,62,74.34,75],66,.93)
    # A sustained sound is physically divided into three slivers.
    scratch(5.22,44,32,1.89,64,-.34,-1)
    for j,at in enumerate((6.059,6.47,6.723)):
        br(at,(37,38,32)[j],.18,72,j*.66-.66,-4)
    keybed(7.33,32,61,-.7,-12)
    A(7.31,31.01,4.73,59,.13,30.31,.92)
    A(7.68,31.46,4.07,53,-.43,32.52,.77)
    scratch(8.61,66,74,3.54,54,.48)
    for i,p in enumerate([75,74,80,69,68,62,63,57,51,50,44,45,39,33,32]):
        at=8.28+3.264*(1-(1-i/14)**1.57)
        br(at,p+(i%3)*.23,.24-i*.009,44+i*2.26,(-1)**i*(.59-i*.019),i*.19)
    crack(11.538,32,70,.32,-1)
    P(12.761,81,49,.161,.12,send=.24)
    keybed(12.975,81,54,-.61)
    P(13.163,80.52,52,2.219)
    G(13.241,80.32,43,2.71,.72)
    halo(13.72,68,62.08,5.28,47,-.35)
    scratch(14.37,32,33,4.86,54,.27)
    R(17.56,26,3.32,48)
    bunch(17.58,[26,44,51,62],62,1.81,.047)
    fog(17.75,63,45.5,1.91,63,.09)
    keybed(19.957,52,70,.61,-16)
    pedal(20.3,60,True,-5)
    for i,dt in enumerate(ATTACKS):
        br(20.57+dt*.083,57-CELL[i],.132,63+(i%2)*8,-.42,.41)
        G(20.566+dt*.083,81+CELL[i]*1.033,57,.42,.51)
    scatter(22.6,1.16,17,40,94,61)
    crack(24.038,27,71,.286,-1)
    reverse(30.39,39,5.73,72,.28)
    halo(24.1,38,42.68,6.37,61,-.27)
    halo(24.37,39,32.18,6.13,52,.21)
    F(24.592,41,5.83,55,.07,78)
    for i,dt in enumerate([0,.09,.18,.35,.85,1.08,1.31,1.49,2.2,2.56,3.11,3.42,3.61,3.79,3.88,4.08,4.2]):
        p=56+ROW[(5*i)%12]+12*(i%3)
        if i in (0,4,8,11,15): P(25.83+dt,p,56+i*.93,.2)
        else: M(25.83+dt,p-12,43+i*1.19,.071,.24)
    scratch(28.64,50,27,1.84,70,-.61)

def two():
    # 31 / The piano's action plays without the keys. The last five
    # contacts of each phrase are increasingly detached from their sound.
    pedal(31.14,61,False,-3)
    keybed(31.21,68,73,.6,1)
    keybed(31.37,60,57,-.52)
    keybed(32.017,79,50,-.75,6)
    br(32.97,39,.23,60,.29)
    for j,(t,length,n,root) in enumerate([
        (33.411,1.44,7,50),(35.16,1.77,11,44),(37.038,3.121,17,51),
        (40.916,1.15,9,45),(42.267,2.99,23,57),(45.52,3.29,29,38),
        (49.859,2.134,16,56),(53.24,3.16,12,44),(56.47,2.02,20,38),
        (58.55,2.33,28,39)]):
        for i in range(n):
            u=i/n
            pos=u+.036*math.sin(u*math.tau)
            at=t+length*pos+.006*dice.uniform(-1,1)
            p=root+ROW[(3*j+i)%12]
            v=(42+1.36*j+18*math.sin(u*math.pi)**2)*dice.uniform(.87,1.061)
            pan=math.sin(j+u*math.pi*1.5)*.74
            if (i+j)%5 in (0,1):
                br(at,p+12*(i%3),.088+.055*(i%2),v,pan,.85*math.sin(i))
            elif (i+j)%5==2: W(at,p+6,v,pan)
            else: keybed(at,p+i%3*16,v*1.08,pan,(i%6)*4-11,.124)
            if i%7==0:
                M(at-.007,root-12,v*1.18,.138,-.21)
                if j>=2: P(at+.007,p+18,v*.95,.13,-pan)
            if j>=4 and (i+2*j)%7==3:
                scatter(at+.026,.175,5,p+35,p,v*.81,1 if i%2 else -1)
        if j in (2,4,6,9): fog(t,root,root+5.57,length,49+j*.95,.22,(-1)**j)
    G(38.11,90.18,52,3.32,.57)
    halo(40.93,45,44.43,7.76,49,-.36)
    F(44.44,55,4.4,47,.43,38)
    bunch(48.751,[32,33,44,50],66,.44)
    reverse(49.51,47,1.2,61,-.25)
    scratch(50.11,64,49,2.14,63,.39)
    A(53.33,32,7.62,65,-.34,37.93,.91)
    A(53.98,44,7.29,59,.34,38.41,.89)
    fog(57.265,32,49.5,4.68,67,-.39)
    for i,t in enumerate([60.83,61.065,61.381,61.724]):
        br(t,38+CELL[i],.28,74+i,-.54+i*.36,-3.03)

def three():
    # 62 / The string splits in six directions, then converges upon A.
    # Each pitch traced here has a partner on the other side of the stage.
    G(62.31,81.18,48,4.51,-.6)
    for j,(p,q,pan) in enumerate([(69,62.72,-.66),(69.084,75.26,.62),
        (57.03,68.71,.28),(81,69.23,-.34),(45.21,38.83,-.19),(45,51.41,.2)]):
        t=62.39+j*.881
        halo(t,p,q,76.96-t,47+j*2,pan,.34)
    scratch(65.89,57,45,8.94,45,.22)
    reverse(75.86,42,5.62,54,-.48)
    P(68.758,86,49,.094,.28,.13)
    P(69.071,87,44,.104,.36,.13)
    keybed(69.395,93,54,-.61,-4)
    P(72.165,45,58,.291,.09,.37)
    br(73.592,50.3,.64,62,-.65,5.88)
    F(74.03,67,4.31,54,.31,77)
    R(78.12,26,2.74,72,.5)
    for i in range(5):
        P(76.11+i*.33,74.1-i*5.82,52+i*3,.47)
    # Two disconnected hands are briefly allowed to resonate.
    for t,keys,v,d in [(78.72,[26,33,45,50],56,4.21),(79.21,[75,80,86],41,2.05),
                       (81.73,[51,57,62],57,2.56),(83.41,[38,44,56,63],63,2.49)]:
        bunch(t,keys,v,d,.058)
    halo(79.08,51,50.49,8.17,52,.53,-1)
    A(80,38,7.36,52,-.31,37.53,.56)
    A(81.6,62.19,5.71,43,.17,63,.27)
    fog(84.62,39,69,2.68,65,.31)
    scratch(84.16,41,68,3.28,73,-.5)
    reverse(87.225,56,2.87,59,.62)
    keybed(88.551,53,64,.24,-13)
    pedal(89.31,48,True,-6)
    halo(89.69,26,26.22,7.81,51,-.23)
    G(90.44,85.49,41,1.99,.54)
    W(91.473,56,47,-.32)
    W(91.555,57,38,.32)
    W(91.828,51,56,-.61)
    W(92.32,62,39,.6)

def four():
    # 93 / The negative of a bell. The stopped piano withdraws one key
    # at each return. The final gesture contains only resonances.
    for j,(at,d,r) in enumerate([(93.2,3.17,50),(96.92,3.79,44),(101.29,5.72,51),
                                 (107.6,8.72,45),(116.78,7.22,38)]):
        if j<4: bunch(at,[r-12,r+1,r+7,r+18][:4-j],59-2*j,.14+.021*j,.013)
        for i in range(j+2):
            dt=d*(i/(j+2))**1.37
            keybed(at+dt+.071,r+12+ROW[(i+3*j)%12],54-i*2,(-1)**i*.6,-3*j+i)
        p=r+(18 if j%2 else 7)
        halo(at,p,p+(-1)**j*(.34+.22*j),d,51+j*1.8,.42*(-1)**j)
        fog(at+.06,r,r+(-1)**j*8.6,d-.08,49+2.25*j,.08)
        if j==4:
            # Let the four swells aim just past 124 s. The splice catches
            # them before the damped head of any one sample can arrive.
            reverse(124.016,38,d*.92+.016,70,.57)
        else:
            reverse(at+d,r,d*.92,53+j*4,.35*(-1)**(j+1))
    F(95.2,73,5.8,48,.39,46)
    br(98.31,74,.15,51,.5)
    br(98.56,75,.13,39,-.5)
    P(99.97,69,59,.24)
    R(107.033,26,3.6,58)
    A(102.2,39.11,4.8,57,-.26,36.8,.8)
    for j,(p,q) in enumerate([(38,38.1),(50,49.56),(69.07,67.23),(75.23,77.14)]):
        halo(108.18+j*1.27,p,q,8.32-j*1.27,49-j*.5,.22*(-1)**j,.8)
    scratch(111.83,71,29.5,4.72,53,.64)
    scatter(114.41,1.88,21,90,29,59,-1)
    reverse(124.013,26,7.130,73,-.27)
    reverse(124.019,62.12,4.391,63,.82)
    reverse(124.023,74.8,2.859,54,-.87)
    A(116.87,38.25,8.06,57,-.28,38,.61)
    A(117.33,37.82,7.42,54,.27,38,.69)
    scratch(118.23,30,50,5.988,61,-.2)
    R(124.042,33,3.472,54,.11)
    R(124.047,39,2.757,55,-.16)
    # There is deliberately no event at 124.000.

def five():
    # 124 / The missing impact is answered by one hammer resetting.
    add(126.36,'action',60,.395,60,.01,col=-7,send=.12)
    pedal(127.11,44,False,-9)
    P(128.26,74,48,1.46,send=1.36)
    P(128.617,75,36,1.02,send=1.29)
    P(129.807,69,55,2.71,send=1.34)
    P(131.949,80,45,2.36,send=1.57)
    # Like looking at the key through a cracked pane. The afterimages
    # diverge vertically while their attacks stay motionless.
    for i,p in enumerate([74,75,69,80]):
        at=130.38+ATTACKS[i]*.112
        halo(at,p,p+(.42,-.52,1.09,-1.61)[i],8.4-i*.4,42-i,(-1)**i*.46,-.58)
    P(133.743,38,53,5.16)
    P(135.672,51,41,2.64)
    G(136.098,79.48,46,3.42,.61)
    G(136.427,79.58,40,3.1,-.61)
    P(137.214,44,43,1.42)
    reverse(140.82,56.5,4.81,47,.37)
    bunch(140.84,[32,39,50,63,69],61,3.16,.081)
    halo(139.11,38,33,8.79,59,-.31)
    halo(139.72,39,44,7.91,49,.4)
    F(142.61,63,5.13,58,.31,29)
    fog(143.86,63,56,3.99,60,-.09,-1)
    for i,p in enumerate((81,75,74,68,69,63,57,56,50,44)):
        dt=3.316*math.sqrt(i/9)
        br(144.128+dt,p+.167*i,.234,54+.85*i,.55-i*.12,-4)
    crack(148.35,32,76,.21)
    scratch(148.39,63,33,2.89,61,.04,-1)
    fog(148.52,51,84,2.649,59,-.37)
    crack(151.43,26,70,.32,-1)
    fog(151.49,39,27,2.4,69,.35,-1)
    A(151.56,37.61,2.39,61,-.22,31,.86)
    reverse(153.808,38,2.21,68,-.27)

def six():
    # 155 / A row appears at different speeds and is progressively
    # transferred from keys to iron. Composed gaps interrupt the process.
    for j,(start,span,r,n,mode) in enumerate([
        (155.24,2.93,53,13,0),(156.59,3.18,39,17,1),(158.3,3.74,64,25,2),
        (160.31,1.68,45,11,0),(162.44,3.47,50,25,0),(163.81,3.61,45,23,1),
        (165.88,1.81,64,18,2),(168.15,4.45,63,26,1),(169.92,4.14,39,25,0),
        (172.468,3.8,68,24,2),(174.34,4.71,39,37,1),(176.11,3.26,51,26,0),
        (179.74,4.422,56,37,0),(180.26,3.919,39,27,2)]):
        a=58+1.33*j
        for i in range(n):
            u=i/n
            q=start+span*(u+.041*math.sin(u*math.tau+0.0)*(-1)**j)
            ii=(i+5*j)%12
            if mode==1: ii=11-ii
            pitch=r+ROW[ii]+12*((i//3+j)%3-1)
            v=a*dice.uniform(.71,.91)*(1.13 if i%7==0 else .96)
            if mode==0:
                if i%7==0: P(q,pitch,v*1.12,.18)
                elif i%7!=4: M(q,pitch+12,v,.068+.04*u,-.31)
            if mode==1:
                if i%4!=3: br(q,pitch+.33*(i%3),span/n*1.41,v,-.15+.71*math.sin(u*12),-3*u)
                else: keybed(q,pitch+20,v,-.61,-1-i%9,.103)
            if mode==2:
                if i%5 in (0,3): G(q,pitch+12.33,v*.97,.65,.63)
                elif i%5==1: W(q,pitch-12,v,.49)
                else: P(q,pitch,v*.86,span/n*1.12,.04,.39)
    halo(157.64,39,38,4.6,59,.23)
    F(163.61,43,4.18,58,.28,70)
    scratch(168.36,61,74,6.39,52,-.36)
    A(170.61,38.32,8.96,56,-.21,38,.87)
    A(172.12,44.16,7.76,55,.47,45,.82)
    fog(176.32,33,61,3.21,64,-.04)
    bunch(179.751,[27,33,38,45],75,.607)
    reverse(184.28,44,4.27,63,-.11)
    R(184.28,32,2.36,53)
    pedal(185.23,58,True,-15)
    scatter(185.65,.718,12,64,35,71)

def seven():
    # 186 / Four black masses. An accelerando of prepared notes crosses
    # a slowing stream of high pitches. The last wall has no centre.
    crack(186.018,26,80,.47)
    crack(187.691,32,76,.29,-1)
    for t,d,n,root,shape in [(187.84,4.94,47,39,0),(193.31,6.41,67,33,1),
                             (200.57,1.43,19,45,0),(202.94,10.92,119,38,1)]:
        for j in range(n):
            u=j/n
            q=t+d*(.65*u+.35*(1-(1-u)**1.73))
            a=(53+21*u)*(1.17 if j%7 in (0,3) else .91)
            p=root+ROW[(j*(5 if shape else 7))%12]
            reg=round(1.14+1.3*math.sin(u*math.tau*2.62))
            if j%7 in (0,3):
                P(q,p+12*reg,a,.155+.08*(1-u),-.05,.63)
                br(q+.008,p-6+.43*u,.195,a*.96,.35,2.31*u)
            elif j%7==1: M(q,p+12,a,.058,-.31)
            elif j%7==5: keybed(q,p+18,a,.71,-8)
            else: br(q,p+12*reg+.23,.099,a,.37*math.sin(j*1.3),-4*u)
        n2=round(n*.69)
        for j in range(n2):
            u=j/n2
            q=t+d*(.54*u+.46*u**1.7)
            p=86-ROW[(j+4)%12]-12*(j%2)
            if j%3: G(q,p+.65*u,51+8*u,.563,.59-u*1.11)
            else: P(q,p+12*(j%2),58,.17,.13,.75)
        if d>2:
            scratch(t+.11,root+17,root-5,d-.01,68,-.28)
            fog(t+.21,root-5,root+23,d-.21,57,.26)
            # Sustain the last metallic crescendo past the cut, keeping its onset.
            stretch=.072 if t==202.94 else 0
            reverse(t+d+stretch,root,d*.68+stretch,67,-.1)
    F(193.33,34,6.51,58,.66,69)
    for j,dt in enumerate([199.591,199.96,200.273]):
        bunch(dt,[33,39,44,50+j,57,63],69,.151,.004)
    A(202.96,26,10.98,66,-.06,31.82,.83)
    A(203.18,44.19,10.83,61,.37,32.16,.92)
    halo(204.46,51,69.02,9.52,54,-.49)
    F(205.29,62,8.74,57,.2,42)
    for j in range(7):
        at=207.5+6.137*(1-(1-j/6)**1.58)
        r=[33,39,45,38,32,27,26][j]
        bunch(at,[r,r+1,r+13,r+18],61+j*2,.342,.012)
    scratch(209.438,38,27,4.495,68,.04)
    R(213.94,26,1.932,65)
    # The 0:3:13:31 rhythm in miniature. It starts close to the listener;
    # with each attack, the ringing grows longer and the stereo field opens.
    for j,step in enumerate(ATTACKS):
        t=214.64+step*.037
        p=38+CELL[j]
        pan=(.03,-.22,.46,-.74)[j]
        add(t,'bolt',p,(.093,.132,.188,.305)[j],80-j*4,pan,p-.67,.83,
            (.12,.32,.73,1.37)[j])
        keybed(t+.007,80+CELL[j],64-3*j,-pan*.56,-11)

def eight():
    # 217 / Absent keys. The first forward stroke of the bell.
    pedal(217.14,53,False,-9)
    for j,step in enumerate(ATTACKS):
        keybed(217.86+step*.132,74+CELL[j],54-j*2,.64-j*.41,-4)
    F(218.62,57,5.747,39,-.31,38.14)
    G(222.16,86.04,38,3.86,.54)
    G(222.43,86.16,29,3.91,-.57)
    halo(221.7,50.11,50.23,5.26,47,.41)
    R(226.53,38,3.71,47)
    keybed(226.852,38,52,-.41,-16)
    # One complete stroke, exactly one octave above the absent fundamental.
    B(228.026,50,71,15.35,-.06)
    P(228.031,38,52,6.39,.16,1.54)
    halo(228.19,50.02,49.79,11.94,42,.49)
    halo(228.36,49.94,50.28,11.9,41,-.48)
    A(229.51,69.03,10.98,39,-.29,68.94,.17)
    A(230.89,79.52,9.52,35,.51,80.02,.12)
    P(233.82,74,39,.79,.03,1.41)
    P(234.31,75,33,.47,.02,1.33)
    fog(235.18,69,38,5.19,49,.1,-1)
    scratch(237.47,43,50,2.94,48,.23)
    # Reverse the first incision; sever the last resonance in mid-air.
    reverse(243.84,45,2.231,52,-.28)
    keybed(241.543,70,54,.62,-7)
    M(242.068,51,43,.11,-.37)
    halo(242.41,45,38,5.19,49,-.36)
    P(243.855,69,52,1.62)
    G(244.69,79.51,41,2.7,.44)
    br(245.45,80.18,.218,51,.01,1)
    scratch(245.59,32,39,1.52,53,-.18)
    # Final sonority. Open from the centre to both sides over 75 ms.
    for i,p in enumerate((26,38,39,44,57,68)):
        P(246.672+.015*i,p,(66,55,48,51,52,57)[i],1.02,
          (-.03,.13,-.22,.34,-.51,.68)[i],send=.96)
    reverse(247.038,38,1.382,67,.11)

def compose():
    global dice
    events.clear()
    dice=random.Random(90210)
    for section in (one,two,three,four,five,six,seven,eight):
        section()
    events.sort()
    return events
