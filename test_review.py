"""Independent checks for REVIEW.md. Lengths in the shell are normalized by L."""
from math import sin,cos,sqrt,pi,acos,dist
from itertools import combinations
from collections import Counter
from fractions import Fraction
import unittest
def model(b=(sqrt(5)-1)/2):
    r=b/(2*sin(pi/7))
    h=sqrt(1-r*r)
    d=sqrt(1-(2*r*sin(pi/14))**2)
    v=[(r*cos(2*pi*(i+j/2)/7),r*sin(2*pi*(i+j/2)/7),(j-1)*d)
       for j in range(3) for i in range(7)]
    v += [(0,0,d+h),(0,0,-d-h)]
    f=[]
    for i in range(7):
        j=(i+1)%7
        f.extend([(22,i,j),(i,j,7+i),(7+i,7+j,j),(7+i,7+j,14+i),
                  (14+i,14+j,7+j),(21,14+i,14+j)])
    return v,f,b

def sides(v,face):
    p,q,r=[v[i] for i in face]
    a=[x-y for x,y in zip(q,p)]
    b=[x-y for x,y in zip(r,p)]
    n=[a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3] for i in range(3)]
    return [sum(c*(x-y) for c,x,y in zip(n,w,p)) for w in v]

def support(v,face,eps=1e-9):
    values=sides(v,face)
    return not(min(values)<-eps and max(values)>eps)


class Shell(unittest.TestCase):
    def test_six_faces_at_b0(self):
        # Indices 0..6 are A, 7..13 are B and 14..20 are C.
        vertices, faces, b = model()
        expected = {
            (0, 1, 7): b, (7, 14, 20): b,
            (0, 7, 13): 1, (1, 7, 8): 1,
            (7, 13, 20): 1, (7, 8, 14): 1,
        }
        actual = [tuple(sorted(face)) for face in faces if 7 in face]
        self.assertCountEqual(actual, expected.keys())
        for face in actual:
            i, j = (k for k in face if k != 7)
            self.assertAlmostEqual(dist(vertices[i], vertices[j]), expected[face])

    def test_face_gluing_and_angles(self):
        v,f,b=model()
        edges=Counter()
        angles=Counter()
        for t in f:
            lengths=sorted(dist(v[i],v[j]) for i,j in combinations(t,2))
            for observed,expected in zip(lengths,[b,1,1]):
                self.assertAlmostEqual(observed,expected)
            edges.update(combinations(sorted(t),2))
            for i in t:
                j,k=set(t)-{i}
                a,c,e=dist(v[i],v[j]),dist(v[i],v[k]),dist(v[j],v[k])
                angles[i]+=acos((a*a+c*c-e*e)/(2*a*c))*180/pi
        self.assertEqual((len(v),len(edges),len(f)),(23,63,42))
        self.assertEqual(set(edges.values()),{2})
        for i in range(23):
            self.assertAlmostEqual(angles[i],252 if i>=21 else 360 if 7<=i<14 else 324)

    def test_supporting_planes(self):
        v,f,b=model()
        triples=list(combinations(range(len(v)),3))
        hull={t for t in triples if support(v,t)}
        self.assertEqual(len(hull),42)
        for t in hull:
            self.assertEqual(sum(abs(x)<1e-9 for x in sides(v,t)),3)
        panels={tuple(sorted(t)) for t in f}
        self.assertEqual(len(hull & panels),28)
        self.assertEqual(panels-hull,{tuple(sorted(t)) for i,t in enumerate(f) if i%6 in (2,3)})
        self.assertEqual(hull-panels,{((i+1)%7,7+k,14+i)
                                     for i in range(7) for k in (i,(i+1)%7)})
        for t in hull-panels:
            lengths=sorted(dist(v[i],v[j]) for i,j in combinations(t,2))
            self.assertAlmostEqual(lengths[0],1)
            self.assertAlmostEqual(lengths[1],1)
            self.assertGreater(lengths[2],1)

    def test_plane_witness(self):
        v,f,_=model()
        signed=sides(v,(7,8,1))
        self.assertLess(signed[0]*signed[14],0)


class IndependentChecks(unittest.TestCase):
    def test_exact_seven_turns(self):
        # Triples represent a + b*q + c*q^2. Reduce q^3 = 1 + 2*q - q^2.
        def step(prev, cur):
            a, b, c = cur
            return (c - prev[0], a + 2*c - prev[1], b - c - prev[2])

        # Each coordinate of a rotating unit vector obeys u[k+1] = q*u[k] - u[k-1].
        # Use twice the x coordinate and divide y by its first positive value.
        zero, one, two = (0, 0, 0), (1, 0, 0), (2, 0, 0)
        x, y = [two, (0, 1, 0)], [zero, one]
        for _ in range(6):
            x.append(step(x[-2], x[-1]))
            y.append(step(y[-2], y[-1]))
        self.assertEqual(len(set(zip(x[:7], y[:7]))), 7)
        self.assertEqual((x[7], y[7]), (two, zero))

    def test_pentagons(self):
        r=(1+sqrt(2))/(1+cos(pi/5)+sin(pi/5))
        points=[(r*sin(2*pi*i/5),1-r+r*cos(2*pi*i/5)) for i in range(5)]
        limits=[max(abs(x),abs(y),(abs(x)+abs(y))/sqrt(2)) for x,y in points]
        for i in (0,2,3):
            self.assertAlmostEqual(limits[i],1)
        for i in (1,4):
            self.assertLess(limits[i],1)
        self.assertGreater(r,1)
        self.assertGreater(dist(points[2],(0,0)),dist(points[0],(0,0)))

    def test_discrete_minimum(self):
        for a in range(1,81):
            for c in range(1,11):
                # Beyond m=81 all costs strictly increase for this grid.
                costs={m:c*m+Fraction(a,m) for m in range(1,82)}
                best=min(costs.values())
                self.assertEqual({m for m in costs if costs[m]==best},
                                 {m for m in costs if c*m*(m-1)<=a<=c*m*(m+1)})
        self.assertEqual({m for m in range(1,10) if m*(m-1)<=8<=m*(m+1)},{3})

    def test_nonlinear_sample(self):
        functions = [lambda x: 1, lambda x: 1+x]
        self.assertTrue(all(f(0)!=0 for f in functions))
        f,g=functions
        self.assertEqual(f(0),g(0))
        self.assertNotEqual(f(1),g(1))

    def test_unlisted_diagonal(self):
        v,f,_=model()
        edges={tuple(sorted(e)) for t in f for e in combinations(t,2)}
        self.assertIn((1,7),edges)
        self.assertNotIn((0,8),edges)
        self.assertGreater(dist(v[0],v[8]),1)
