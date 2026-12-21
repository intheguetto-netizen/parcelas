"""Generador de códigos QR mínimo (modo byte, corrección M, versiones 1-6), sin dependencias.
Uso: python3 tools/qr.py URL > qr.svg
Sigue la norma ISO/IEC 18004 (mismo algoritmo que el generador de referencia de Project Nayuki)."""
import sys

# (datos por bloque, número de bloques, ECC por bloque) para nivel M
SPEC = {1: (16, 1, 10), 2: (28, 1, 16), 3: (44, 1, 26), 4: (32, 2, 18), 5: (43, 2, 24), 6: (27, 4, 16)}
ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34]}

def gf_mul(a, b):
    r = 0
    for i in range(7, -1, -1):
        r = (r << 1) ^ ((r >> 7) * 0x11D)
        r ^= ((b >> i) & 1) * a
    return r & 0xFF

def rs_ecc(data, n):
    gen = [0] * (n - 1) + [1]
    root = 1
    for _ in range(n):
        for j in range(n):
            gen[j] = gf_mul(gen[j], root)
            if j + 1 < n: gen[j] ^= gen[j + 1]
        root = gf_mul(root, 2)
    res = [0] * n
    for b in data:
        f = b ^ res.pop(0); res.append(0)
        for i in range(n): res[i] ^= gf_mul(gen[i], f)
    return res

def encode(text):
    data = text.encode("utf-8")
    for ver in range(1, 7):
        dpb, nb, ecc = SPEC[ver]
        if 4 + 8 + 8 * len(data) <= dpb * nb * 8: break
    else:
        raise ValueError("texto demasiado largo")
    cap = dpb * nb * 8
    bits = [0, 1, 0, 0] + [(len(data) >> i) & 1 for i in range(7, -1, -1)]
    for b in data: bits += [(b >> i) & 1 for i in range(7, -1, -1)]
    bits += [0] * min(4, cap - len(bits))
    bits += [0] * (-len(bits) % 8)
    words = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = 0xEC
    while len(words) < dpb * nb: words.append(pad); pad ^= 0xEC ^ 0x11
    blocks = [words[i * dpb:(i + 1) * dpb] for i in range(nb)]
    eccs = [rs_ecc(b, ecc) for b in blocks]
    final = [b[i] for i in range(dpb) for b in blocks] + [e[i] for i in range(ecc) for e in eccs]

    size = 17 + 4 * ver
    M = [[False] * size for _ in range(size)]
    F = [[False] * size for _ in range(size)]
    def setf(x, y, v): M[y][x] = v; F[y][x] = True
    for i in range(size):
        setf(6, i, i % 2 == 0); setf(i, 6, i % 2 == 0)
    for cx, cy in [(3, 3), (size - 4, 3), (3, size - 4)]:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < size and 0 <= y < size:
                    d = max(abs(dx), abs(dy)); setf(x, y, d not in (2, 4))
    al = ALIGN[ver]
    for a in al:
        for b in al:
            if (a == 6 and b == 6) or (a == 6 and b == al[-1]) or (a == al[-1] and b == 6): continue
            for dy in range(-2, 3):
                for dx in range(-2, 3): setf(a + dx, b + dy, max(abs(dx), abs(dy)) != 1)
    def format_bits(mask):
        d = mask  # nivel M = 0
        r = d
        for _ in range(10): r = (r << 1) ^ ((r >> 9) * 0x537)
        bits = (d << 10 | r) ^ 0x5412
        b = lambda i: (bits >> i) & 1 == 1
        for i in range(6): setf(8, i, b(i))
        setf(8, 7, b(6)); setf(8, 8, b(7)); setf(7, 8, b(8))
        for i in range(9, 15): setf(14 - i, 8, b(i))
        for i in range(8): setf(size - 1 - i, 8, b(i))
        for i in range(8, 15): setf(8, size - 15 + i, b(i))
        setf(8, size - 8, True)
    format_bits(0)
    i = 0; right = size - 1; nbits = len(final) * 8
    while right >= 1:
        if right == 6: right = 5
        for vert in range(size):
            for j in range(2):
                x = right - j; up = ((right + 1) & 2) == 0
                y = size - 1 - vert if up else vert
                if not F[y][x] and i < nbits:
                    M[y][x] = (final[i >> 3] >> (7 - (i & 7))) & 1 == 1; i += 1
        right -= 2
    masks = [lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0, lambda x, y: (x + y) % 3 == 0,
             lambda x, y: (x // 3 + y // 2) % 2 == 0, lambda x, y: x * y % 2 + x * y % 3 == 0,
             lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0, lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0]
    def apply(m):
        for y in range(size):
            for x in range(size):
                if not F[y][x] and masks[m](x, y): M[y][x] = not M[y][x]
    def penalty():
        p = 0
        for grid in (M, [list(r) for r in zip(*M)]):
            for row in grid:
                run = 1
                for k in range(1, size):
                    if row[k] == row[k - 1]: run += 1
                    else:
                        if run >= 5: p += run - 2
                        run = 1
                if run >= 5: p += run - 2
                s = "".join("1" if v else "0" for v in row)
                p += 40 * (s.count("10111010000") + s.count("00001011101"))
        for y in range(size - 1):
            for x in range(size - 1):
                if M[y][x] == M[y][x + 1] == M[y + 1][x] == M[y + 1][x + 1]: p += 3
        dark = sum(map(sum, M)); p += abs(dark * 20 - size * size * 10) // (size * size) * 10
        return p
    best = None
    for m in range(8):
        apply(m); format_bits(m); pen = penalty()
        if best is None or pen < best[0]: best = (pen, m)
        apply(m)
    apply(best[1]); format_bits(best[1])
    return M

def svg(M, color="#2B2320", border=2):
    n = len(M); d = "".join(f"M{x + border} {y + border}h1v1h-1z" for y in range(n) for x in range(n) if M[y][x])
    s = n + 2 * border
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" shape-rendering="crispEdges"><rect width="{s}" height="{s}" fill="#fff"/><path d="{d}" fill="{color}"/></svg>'

if __name__ == "__main__":
    sys.stdout.write(svg(encode(sys.argv[1])))
