"""Generate the game's original non-musical foley and car transition.

Rebuild with Python 3, NumPy, SciPy and FFmpeg.  All sounds are synthesised,
so there are no recordings, speech or external samples to redistribute.
"""
from pathlib import Path
import subprocess
import numpy as np
from scipy import signal

OUT = Path(__file__).resolve().parents[2] / "Menu/adventure/sounds"
SR = 32000
rng = np.random.default_rng(1950)
tau = 2*np.pi


def time(seconds):
    return np.arange(round(seconds*SR))/SR


def gate(t, start, end, attack=.015, release=.05):
    a = np.clip((t-start)/attack, 0, 1)
    b = np.clip((end-t)/release, 0, 1)
    return np.sin(1.5708*a)**2 * np.sin(1.5708*b)**2


def hiss(t, lo, hi):
    sos = signal.butter(3, (lo, hi), btype="bandpass", fs=SR, output="sos")
    out = signal.sosfilt(sos, rng.normal(size=t.size))
    return out / (np.std(out) + 1e-8)


def motor(hz, t, harmonics):
    phase = tau*np.cumsum(hz+0.0*t)/SR
    return sum(a*np.sin((i+1)*phase+.87*i) for i,a in enumerate(harmonics))


def knock(t, when, weight=1., pitch=108., length=.052):
    dt = np.maximum(0, t-when)
    ring = motor(pitch*(1+.8*np.exp(-110*dt)), t, (1,.56,.20,.14))
    ring += .38*hiss(t,pitch,2.4*pitch)
    return weight*gate(t, when, when+length*6.2, .001, .01)*(
        ring*np.exp(-dt/length)+.75*hiss(t,1400,6000)*np.exp(-dt/.009))


def write(name, x, peak=.74):
    # A short early reflection and a hard zero at both file boundaries.
    x = np.asarray(x)
    for lag, amp in ((.013,.105),(.036,.063),(.068,.032)):
        n = round(lag*SR)
        x[n:] += amp*x[:-n]
    t = np.arange(len(x))/SR
    x *= gate(t,0,t[-1],.005,.035).reshape((-1,)+(1,)*(x.ndim-1))
    x = np.tanh(x*0.31/(np.std(x)+1e-8))
    x *= peak / np.max(np.abs(x))
    output = OUT / (name+".ogg")
    subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(SR),
                    "-ac",str(1 if x.ndim==1 else 2),"-i","pipe:0","-c:a",
                    "libvorbis","-q:a","5","-map_metadata","-1",str(output)],
                   input=np.ascontiguousarray(32767*x, dtype="<i2").tobytes(),check=True)
    print(f"{name:12} {len(t)/SR:.2f} s  {output.stat().st_size/1024:.1f} KiB")


def travel():
    t = time(5.15)
    # A heavy door seats, revs build under acceleration, one gear change.
    rpm = np.interp(t,[0,.64,1.34,2.08,2.17,3.21,4.0,4.77,5.15],
                    [885,1010,2020,2890,1690,2460,1740,930,855])
    rpm += 8*np.sin(29*t)+2.4*hiss(t,1.1,7)
    engine = motor(rpm/30,t,(.9,.75,.30,.21,.15,.11,.08,.043,.039,.028))
    engine *= np.interp(t,[.0,.6,.87,2,2.18,2.4,3.3,4,5],[.13,.14,.43,.58,.22,.46,.39,.2,.1])
    seat = knock(t,.125,.55,190,.027)+knock(t,.234,1.5,68,.102)+knock(t,.265,.9,124,.082)
    road = (.35*hiss(t,47,145)+.064*hiss(t,280,1850)) * gate(t,.42,4.93,1.92,1.32)
    drive = gate(t,.06,5.01,.36,.48)*(engine+road)+seat
    drive += knock(t,2.15,.22,127)+knock(t,4.62,.49,244,.029)+knock(t,4.739,.7,101)
    # A passing car moves left to right with a Doppler shift and tyre wash.
    position = (t-2.95)*17
    distance = np.hypot(position,4.5)
    pan = position/distance
    rush = (motor(121/(1+pan*.059),t,(.27,.23,.084,.085))
            +.24*hiss(t,225,1720)+.07*hiss(t,1690,4950))*4.5/distance
    stereo = []
    for side in (-1,1):
        window = .047*hiss(t,260,2200)*gate(t,1.0,4.44,1.47,1.19)
        stereo.append(drive+rush*gate(t,.32,4.86,.8,1.02)*np.sqrt(.6+.51*side*pan)+window)
    write("drive", np.column_stack(stereo),.84)


def elevator():
    t = time(2.07)
    speed = gate(t,.074,1.86,.32,.49)
    friction = hiss(t,176,785)*.19 + hiss(t,1140,3220)*.05
    slides = motor(64+40*speed+np.sin(t*21)*1.6,t,(.35,.22,.15,.11)) + friction
    belt = knock(t,.063,.76,103,.044)+knock(t,1.823,.83,89,.065)+knock(t,1.893,.46,174)
    write("slide",slides*speed+slabs(t,speed)+belt)
    t = time(8.35)
    running = gate(t,.082,8.05,1.32,1.29)
    hum = motor(31+27*running+np.sin(t*11)*.4, t,(.6,.38,.28,.09,.16,.09,.04))
    hum += .22*hiss(t,45,165)+.046*hiss(t,245,939)
    tremor = 1+.08*np.sin(2*np.pi*t*2.7)+.035*hiss(t,3,7.6)
    trip = knock(t,.073,1.1,95,.062)+hum*tremor*running
    for s in np.linspace(1.34,6.91,11):
        trip += knock(t,s,.113,87,.039)
    write("ride",trip+knock(t,7.88,.97,83,.097)+knock(t,7.99,.64,192,.038))
    t = time(1.37)
    chime = sum(a*np.sin(tau*f*t)*np.exp(-t*tau0)
                for f,a,tau0 in ((1041,1,3.8),(1564,.29,5.2),(2696,.19,7.1),(4169,.05,12)))
    write("arrival",chime+.11*knock(t,.006,.8,301),.45)


def slabs(t, x):
    return x * (.09*np.sin(145*t+2.6*np.sin(21*t))+.07*hiss(t,64,126))


def foley():
    t=time(1.09)
    drag = knock(t,.038,.75,257,.029)+knock(t,.081,.88,167,.034)
    drag += gate(t,.082,.86,.27,.25)*(.08*hiss(t,107,732)+.12*motor(169+np.sin(29*t)*4,t,(1,.6,.26)))
    write("door",drag+knock(t,.875,.62,87,.061))
    t=time(.22)
    write("key", knock(t,.008,.71,453,.011)+knock(t,.091,.33,281,.014)
          +.28*gate(t,.031,.103,.004,.014)*np.sin(tau*1640*t),.41)
    t=time(.68)
    write("denied",gate(t,.03,.43,.01,.03)*motor(154,t,(.7,.45,.16,.3,.2,.11,.18)),.43)
    write("latch",knock(t,.051,1,221)+knock(t,.124,.58,372,.018)
          +.37*gate(t,.02,.43,.03,.074)*motor(99,t,(.9,.67,.29,.45,.36,.17,.22)),.58)
    t = time(1.24)
    zip_env = gate(t,.36,.94,.13,.11)
    rustle = hiss(t,320,4800)*(.09+.03*np.sin(34*t))
    zipper = (.48*hiss(t,1790,7420)+.26*hiss(t,609,1634))*(.5+.45*np.sin(2*np.pi*(122*t+33*t*t)))
    write("zip",rustle+zip_env*zipper+knock(t,.19,.61,133)+knock(t,.92,.4,352,.021),.63)
    write("cloth",gate(t,.0,1.2,.23,.31)*(.65+.25*np.sin(t*15)+.15*np.sin(t*29))*
          (hiss(t,255,1620)+.34*hiss(t,1890,8400)),.34)
    t = time(.34)
    step = knock(t,.022,.87,91,.053)+knock(t,.115,.56,188,.044)
    write("step",step+.35*gate(t,.043,.234,.032,.08)*hiss(t,450,1030),.44)
    t = time(4.20)
    breath = (.66*gate(t,.07,1.71,.69,.74)+.86*gate(t,1.91,4,.78,1.11))
    write("breath",breath*(hiss(t,225,870)+.36*hiss(t,1200,3850)),.24)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    travel()
    elevator()
    foley()
