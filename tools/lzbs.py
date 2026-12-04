"""LZ codec of Brave Saga 2 (*.LZ in PACK_M / PACK_C / PACK_IG ...).

Decoder in the EXE: 0x800405B8 (a0 = src, a1 = dst); bit reader 0x80040888.
Format: u32 output size, then one stream of 32-bit LE words shared by three sub-streams,
each fetching its next word from the input at the moment it runs dry:
  bits  : MSB first (flags, length codes)
  bytes : 4 per word, LSB first (literals, short offsets)
  halves: 2 per word, low half first (long match codes)
Tokens:
  0                      literal: next byte
  1 0 byte  n:2          short match, offset = byte - 256 (-256..-1);
                         n<3: len n+2 (2..4); n=3: unary k (k ones, one zero): k=0 -> 5,
                         else len 6 + getbits(k)
  1 1 half               long match, offset = sext16(half | 0xE000) (-8192..-1),
                         f = half >> 13: f<7: len f+3 (3..9); f=7: unary k: k=0 -> 10,
                         else len 11 + getbits(k)
Copies are ordinary overlapping LZ copies.

    python tools/lzbs.py d <in.lz> <out>      decompress
    python tools/lzbs.py c <in> <out.lz>      compress
    python tools/lzbs.py test <dir>           round-trip every *.LZ in a folder
"""
import struct
import sys


def decompress(d):
    size = struct.unpack_from('<I', d, 0)[0]
    pos = [4]

    def word():
        w = struct.unpack_from('<I', d, pos[0])[0]
        pos[0] += 4
        return w
    st = {'v0': 0, 'v1': 0, 'b': 0, 'bn': 0, 'h': 0, 'hn': 0}

    def bit():
        if st['v1'] == 0:
            st['v0'] = word()
            st['v1'] = 32
        st['v1'] -= 1
        b = st['v0'] >> 31
        st['v0'] = (st['v0'] << 1) & 0xFFFFFFFF
        return b

    def bits(n):
        v = 0
        for _ in range(n):
            v = (v << 1) | bit()
        return v

    def byte():
        if st['bn'] == 0:
            st['b'] = word()
            st['bn'] = 4
        st['bn'] -= 1
        c = st['b'] & 0xFF
        st['b'] >>= 8
        return c

    def half():
        if st['hn'] == 0:
            st['h'] = word()
            st['hn'] = 2
        st['hn'] -= 1
        c = st['h'] & 0xFFFF
        st['h'] >>= 16
        return c

    def unary():
        k = 0
        while bit():
            k += 1
        return k
    out = bytearray()
    while len(out) < size:
        if not bit():
            out.append(byte())
            continue
        if not bit():
            off = byte() - 256
            n = bits(2)
            if n < 3:
                ln = n + 2
            else:
                k = unary()
                ln = 5 if k == 0 else 6 + bits(k)
        else:
            h = half()
            off = ((h | 0xE000) ^ 0x8000) - 0x8000
            f = h >> 13
            if f < 7:
                ln = f + 3
            else:
                k = unary()
                ln = 10 if k == 0 else 11 + bits(k)
        s = len(out) + off
        assert s >= 0, 'bad offset'
        for i in range(ln):
            out.append(out[s + i])
    return bytes(out[:size])


class _Writer:
    """Serialise tokens in the decoder's fetch order."""

    def __init__(self):
        self.words = []
        self.bw = None      # index of current bit word
        self.bn = 0         # bits used in it
        self.yw = None
        self.yn = 4
        self.hw = None
        self.hn = 2

    def bit(self, b):
        if self.bw is None or self.bn == 32:
            self.words.append(0)
            self.bw = len(self.words) - 1
            self.bn = 0
        if b:
            self.words[self.bw] |= 1 << (31 - self.bn)
        self.bn += 1

    def bits(self, v, n):
        for i in range(n - 1, -1, -1):
            self.bit((v >> i) & 1)

    def byte(self, c):
        if self.yn == 4:
            self.words.append(0)
            self.yw = len(self.words) - 1
            self.yn = 0
        self.words[self.yw] |= c << (8 * self.yn)
        self.yn += 1

    def half(self, h):
        if self.hn == 2:
            self.words.append(0)
            self.hw = len(self.words) - 1
            self.hn = 0
        self.words[self.hw] |= h << (16 * self.hn)
        self.hn += 1

    def ext(self, v):
        """unary k + k-bit value with v >= 0 meaning len = base + v (k >= 1)."""
        k = max(1, v.bit_length())
        for _ in range(k):
            self.bit(1)
        self.bit(0)
        self.bits(v, k)


def _cost(off, ln):
    if -256 <= off and ln <= 4:
        return 12
    return 20 if ln <= 9 else 24


def compress(data, window=8192, maxlen=4096, max_chain=64):
    n = len(data)
    w = _Writer()
    heads = {}
    prev = [-1] * n

    def insert(i):
        if i + 2 < n:
            k = data[i:i + 3]
            prev[i] = heads.get(k, -1)
            heads[k] = i

    def find(i):
        best_len, best_off = 0, 0
        if i + 1 >= n:
            return 0, 0
        # 2-byte short match (offset <= 256) when no 3-byte match
        j = prev_chain_start(i)
        tries = 0
        while j >= 0 and i - j <= window and tries < max_chain:
            ln = 0
            m = min(maxlen, n - i)
            while ln < m and data[j + ln] == data[i + ln]:
                ln += 1
            if ln > best_len or (ln == best_len and i - j < -best_off):
                best_len, best_off = ln, j - i
                if ln == m:
                    break
            j = prev[j]
            tries += 1
        if best_len < 3:
            best_len = 0
            for d in range(1, min(256, i) + 1):
                if data[i - d] == data[i] and data[i - d + 1] == data[i + 1]:
                    best_len, best_off = 2, -d
                    break
        return best_len, best_off

    def prev_chain_start(i):
        if i + 2 >= n:
            return -1
        return heads.get(data[i:i + 3], -1)

    i = 0
    while i < n:
        ln, off = find(i)
        if ln >= 3 and off < -256 and ln <= 3:
            pass
        if ln >= 2 and not (ln == 2 and off < -256):
            # lazy check: a longer match at i+1?
            insert(i)
            ln2, off2 = find(i + 1) if i + 1 < n else (0, 0)
            if ln2 > ln + 1:
                w.bit(0)
                w.byte(data[i])
                i += 1
                continue
            _emit(w, off, ln)
            for k in range(1, ln):
                insert(i + k)
            i += ln
        else:
            insert(i)
            w.bit(0)
            w.byte(data[i])
            i += 1
    out = struct.pack('<I', n) + b''.join(struct.pack('<I', x) for x in w.words)
    return out


def _emit(w, off, ln):
    w.bit(1)
    if off >= -256 and ln <= 5 or (off >= -256 and ln >= 6 and False):
        w.bit(0)
        w.byte(off + 256)
        if ln <= 4:
            w.bits(ln - 2, 2)
        else:
            w.bits(3, 2)
            w.bit(0)            # unary k = 0 -> len 5
        return
    if off >= -256 and ln >= 6:
        w.bit(0)
        w.byte(off + 256)
        w.bits(3, 2)
        w.ext(ln - 6)
        return
    w.bit(1)
    assert -8192 <= off < 0
    lo = off & 0x1FFF
    if ln <= 9:
        w.half(((ln - 3) << 13) | lo)
    else:
        w.half((7 << 13) | lo)
        if ln == 10:
            w.bit(0)
        else:
            w.ext(ln - 11)


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'd':
        open(sys.argv[3], 'wb').write(decompress(open(sys.argv[2], 'rb').read()))
    elif c == 'c':
        open(sys.argv[3], 'wb').write(compress(open(sys.argv[2], 'rb').read()))
    elif c == 'test':
        import glob
        import os
        for f in sorted(glob.glob(os.path.join(sys.argv[2], '*.LZ')))[:int(sys.argv[3]) if len(sys.argv) > 3 else None]:
            src = open(f, 'rb').read()
            raw = decompress(src)
            re = compress(raw)
            ok = decompress(re) == raw
            print('%-14s %7d -> %7d  recompressed %7d  %s' % (os.path.basename(f), len(src), len(raw), len(re), 'OK' if ok else 'FAIL'))
