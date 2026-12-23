"""bois des portes, comptoirs et cadres : noyer (Poly Haven, CC0) à la place de l'ancien placage rougeâtre"""
import os; H = os.path.dirname(os.path.abspath(__file__)); s = open(H+'/textures5.py').read().split('# asphalte clair')[0]; exec(s)
R90 = lambda a: np.rot90(a).copy()
c = R90(sat(get('walnut_veneer_02', 'diff'), .82)); c = np.clip(c, 0, 1)**1.35; c = c/c.mean()*.30; n = R90(get('walnut_veneer_02', 'nor_gl')); g = bruit(3); ecrit('wood', c*(.9+.2*e(g))*np.array([1.03, 1., .93]), n, .52+.12*g)
