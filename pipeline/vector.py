"""Shared SVG drawing primitives. Authoring coordinates are screen pixels, y down."""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INK = "#201d26"
def path(d, fill="none", stroke=INK, w=2, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
def line(x1,y1,x2,y2,color=INK,w=2):
    return path(f"M{x1},{y1} L{x2},{y2}",stroke=color,w=w)
def rect(x,y,w,h,fill,stroke="none",sw=1,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def ell(x,y,rx,ry,fill,stroke="none",sw=1):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def group(body, transform="", opacity=1):
    return f'<g transform="{transform}" opacity="{opacity}">{body}</g>'
def text(x,y,label,size,fill,anchor="middle",weight="normal",font="DejaVu Sans",extra=""):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{escape(str(label))}</text>'
def svg(body,box,pixels=None,defs=""):
    x,y,w,h=box
    pw,ph=pixels or (w,h)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw}" height="{ph}" viewBox="{x} {y} {w} {h}"><defs>{defs}</defs>{body}</svg>'
def linear(name,a,b,vertical=True):
    xy='x2="0" y2="1"' if vertical else 'x2="1" y2="0"'
    return f'<linearGradient id="{name}" x1="0" y1="0" {xy}><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
def glow(name,center,opacity=0.7):
    return f'<radialGradient id="{name}"><stop stop-color="{center}" stop-opacity="{opacity}"/><stop offset=".48" stop-color="{center}" stop-opacity="{opacity*.32}"/><stop offset="1" stop-color="{center}" stop-opacity="0"/></radialGradient>'
