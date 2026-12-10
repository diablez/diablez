"""Dynamic Continuum — deterministic, dependency-free SVG generation.
Run: python src/generate_continuum.py (from any directory).
The 70 curves form a continuous phase-driven mathematical field.
"""
from math import sin, cos, pi, tau
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'assets'
CURVES = 70
SEGMENTS = 12
FRAMES = 24
DURATION = 20
WIDTH, HEIGHT = 720, 260
START_PHASE = .3 * tau


def ordinate(t, u, p):
    return 130 + 1.25 * (65 * sin(pi*t)*sin(tau*t+u*3.8+p)*cos(u*2.5) + u*65*cos(pi*t+p))


def derivative(t, u, p):
    a = tau*t+u*3.8+p
    return 1.25 * (65*cos(u*2.5)*(pi*cos(pi*t)*sin(a)+tau*sin(pi*t)*cos(a))-u*65*pi*sin(pi*t+p))


def path(u, p):
    # Cubic Hermite interpolation of the analytic curve; matching path topology
    # at every phase permits native SMIL interpolation without scripting.
    dx = 688 / SEGMENTS
    h = 1 / SEGMENTS
    result = [f'M16 {ordinate(0,u,p):.2f}']
    for k in range(SEGMENTS):
        a, b = k*h, (k+1)*h
        y0,y1=ordinate(a,u,p),ordinate(b,u,p)
        c1=y0+derivative(a,u,p)*h/3
        c2=y1-derivative(b,u,p)*h/3
        x=16+k*dx
        result.append(f'C{x+dx/3:.2f} {c1:.2f} {x+2*dx/3:.2f} {c2:.2f} {x+dx:.2f} {y1:.2f}')
    return ''.join(result)


def build(ink, animated):
    start=[path(i/(CURVES-1)-.5,START_PHASE) for i in range(CURVES)]
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">',
           '<title id="title">Dynamic Continuum</title>', '<desc id="desc">Seventy continuous mathematical curves form a phase-driven field.</desc>']
    if animated:
        parts.append('<style>.still{display:none}@media(prefers-reduced-motion:reduce){.motion{display:none}.still{display:inline}}</style>')
    parts.append(f'<g fill="none" stroke="{ink}" stroke-width="0.85" stroke-opacity="0.62" stroke-linecap="round">')
    if animated:
        parts.append('<g class="motion">')
        for i,d in enumerate(start):
            u=i/(CURVES-1)-.5
            values=[path(u,START_PHASE+tau*k/FRAMES) for k in range(FRAMES)]
            values.append(values[0]) # exact closed loop
            parts.append(f'<path d="{d}"><animate attributeName="d" dur="{DURATION}s" repeatCount="indefinite" values="{";".join(values)}"/></path>')
        parts.append('</g><g class="still">')
    parts.extend(f'<path d="{d}"/>' for d in start)
    if animated: parts.append('</g>')
    parts.append('</g></svg>')
    return '\n'.join(parts)+'\n'


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for theme,ink in [('light','#191b1c'),('dark','#e8e9e2')]:
        for animated in (True,False):
            name=f'continuum-{theme}{"" if animated else "-static"}.svg'
            (OUT/name).write_text(build(ink,animated),encoding='utf-8')
            print(name)
