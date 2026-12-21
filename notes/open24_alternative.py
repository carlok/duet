r"""Open24, exploratory: do left or right alternative E20911 loops satisfy E13102 or its mirror E33273 under six readings of the
operation (x*y, y*x, x\y, y\x, x/y, y/x)? E, 30 s each. Output: notes/open24_alternative.out.
  podman run --rm -v "$PWD/notes:/n:ro" -i soup-sat python3 - < notes/open24_alternative.py
"""
import sys; sys.argv = ['x']
exec(open('/n/open24.py').read().split("if __name__ == '__main__':")[0])
ENC = {'x*y': 'm({a},{b})', 'y*x': 'm({b},{a})', 'x\\y': 'l({a},{b})', 'y\\x': 'l({b},{a})', 'x/y': 'r({a},{b})', 'y/x': 'r({b},{a})'}
def D(f, a, b): return f.format(a=a, b=b)
B = QUASI + LAW + LEFT
idn = {'right alternative': 'm(m(Y,X),X)=m(Y,m(X,X))', 'left alternative': 'm(m(X,X),Y)=m(X,m(X,Y))'}
for iname, iax in idn.items():
    for en, f in ENC.items():
        e13 = 'X=' + D(f, 'Y', D(f, D(f, 'Z', D(f, 'X', D(f, 'X', 'Z'))), 'Y'))
        e33 = 'X=' + D(f, D(f, 'Y', D(f, D(f, D(f, 'Z', 'X'), 'X'), 'Z')), 'Y')
        for lname, g in (('E13102', e13), ('E33273', e33)):
            r = prove(f'{iname} {en} {lname}', B + f'fof(i,axiom,![X,Y]: {iax}).\n', f'![X,Y,Z]: {g}', 'E', 30)
            print(iname, en, lname, r[2], r[3], flush=True)
