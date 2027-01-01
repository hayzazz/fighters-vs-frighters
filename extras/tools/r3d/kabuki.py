"""the Shinigami's mask: white lacquer, red war paint, black brows, a mouth turned down"""
import math
from core import *
def mask(s, m, hl, HR, c, p, S_, ey):
    m.i['mask_'] = len(m.l); m.l.append(dict(ramp=['#a8a098', '#d8d0c6', '#f2ede2', '#fffdf6', '#ffffff'], c='#f2ede2', sh=.05, w=1.3)); m.i['maskr'] = len(m.l); m.l.append(dict(ramp=['#4a0a12', '#7c141e', '#b4242c', '#d8484a', '#f08c84'], c='#b4242c'))
    s.group(2.2); s.ell(m('mask_'), hl(5.4, -1.8, 0), (7.4, 11.6, 9.6), HR); s.ell(m('mask_'), hl(6.4, -9.4, 0), (5.6, 5.4, 6.0), HR); G = s.g; s.group(.8); s.cone(m('mask_'), hl(12.0, 1.0, 0), hl(13.8, -3.4, 0), 1.0, 1.7); s.group(.4); s.chain(m('maskr'), [hl(3.0, -10, -8.6), hl(2.0, -18, -9.4), hl(1.0, -25, -8.6)], [1.1, .9, .6])
    if s.pt(hl(12, 0, 0))[2] > s.pt(c)[2] - 1.0: return      # (turned away from us)
    def paint(z):
        H = [G]; U = z.R * S_; g = lambda y, zz: z.fr(hl(5.4 + 7.4 * math.sqrt(max(.04, 1 - ((y + 1.8) / 12.6) ** 2 - (zz / 10.4) ** 2)), y, zz)); R_ = (190, 26, 34); K = (18, 12, 18)
        for q in (-1, 1):
            z.poly([g(2.4, q * 1.4), g(6.6, q * 3.0), g(9.2, q * 6.8), g(6.6, q * 7.4), g(4.0, q * 5.0)], R_, H); z.stroke([g(-.6, q * 7.8), g(-4.4, q * 6.2), g(-8.4, q * 6.4)], [2.0 * U, 1.7 * U, .5 * U], R_, H); z.stroke([g(-3.0, q * 2.6), g(-6.0, q * 4.0), g(-9.8, q * 3.8)], [.6 * U, 1.3 * U, .4 * U], R_, H)
            z.stroke([g(3.6, q * 1.7), g(5.4, q * 4.2), g(7.8, q * 7.6)], [2.0 * U, 1.7 * U, .6 * U], K, H)      # brows
            x, y = g(.4, q * 4.3); a = z.fr(hl(12, .4, 0))[0]; w = 2.7 * U * (1 if q < 0 else .84); z.poly([(x - w, y + (.9 if q < 0 else -.9) * U * -1), (x, y - 1.7 * U), (x + w, y + (.9 if q > 0 else -.9) * U * -1), (x, y + 1.6 * U)], K, H); z.oval(x, y, 1.45 * U, 1.35 * U, (255, 190, 40) if ey > .3 else (60, 44, 40), H); z.oval(x, y, .6 * U, .8 * U, (120, 10, 14) if ey > .3 else K, H)
        op = p.get('open', 0); z.poly([g(-7.6, -4.0), g(-6.6, 0), g(-7.6, 4.0), g(-10.0 - 1.6 * op, 3.0), g(-9.0 - 2.4 * op, 0), g(-10.0 - 1.6 * op, -3.0)], R_, H); z.poly([g(-7.9, -2.8), g(-7.3, 0), g(-7.9, 2.8), g(-9.0 - 1.6 * op, 2.0), g(-8.5 - 2.2 * op, 0), g(-9.0 - 1.6 * op, -2.0)], K, H); z.stroke([g(9.6, 0), g(6.6, 0)], [.5 * U, 1.3 * U], R_, H)
    s.hd.append(paint)
