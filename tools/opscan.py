"""Summarise each EVD op handler of the BS2 interpreter (operand-length analysis aid).
python tools/opscan.py [op...]
Linear pass with register aliases: reg -> offset from operand start (op+1).
Reports: PC stores (sw x,0x14($t0)) with offsets, s16 fields added to PC aliases
(jump fields: field offset, base offset), other ctx stores of PC aliases.
"""
import re, sys
sys.path.insert(0, 'tools')
from mips import Exe
x = Exe('work/source/disc1/SLPS_025.80')
T = 0x8001CE1C
N = 150
hs = [x.word(T + 4 * i) for i in range(N)]
starts = sorted(set(hs)) + [0x8001F5B0]


def scan(op):
    h = hs[op]
    end = starts[starts.index(h) + 1]
    ins = x.dis(h, (end - h) // 4)
    al = {'$t1': 0}          # pc aliases
    fld = {}                 # reg -> ('f', off) loaded halfword field (lwr off)
    s16 = {}                 # reg -> field off after sign-extension
    sh = {}
    pcst, jumps, other, reads = [], [], [], set()
    for a, m, o in ins:
        p = [q.strip() for q in o.split(',')]
        mm = re.match(r'(-?\w*)\((\$\w+)\)', p[-1]) if p else None
        if m == 'lw' and mm and mm.group(2) == '$t0' and mm.group(1) == '0x14':
            al[p[0]] = 0; continue
        if m in ('lbu', 'lb', 'lhu', 'lh', 'lw', 'lwr', 'lwl') and mm and mm.group(2) in al:
            k = al[mm.group(2)] + int(mm.group(1) or '0', 0)
            if m == 'lwr':
                fld[p[0]] = k; reads.update((k, k + 1))
            elif m == 'lwl':
                reads.update((k - 3, k - 2))
            else:
                reads.add(k)
            al.pop(p[0], None)
            continue
        if m == 'move':
            if p[1] in al: al[p[0]] = al[p[1]]
            else: al.pop(p[0], None)
            if p[1] in fld: fld[p[0]] = fld[p[1]]
            if p[1] in s16: s16[p[0]] = s16[p[1]]
            continue
        if m == 'addiu' and p[1] in al:
            al[p[0]] = al[p[1]] + int(p[2], 0); continue
        if m == 'sra' and p[2] == '0x10':
            if p[1] in sh:
                s16[p[0]] = sh[p[1]]          # low half (after sll 16)
            elif p[1] in fld:
                s16[p[0]] = fld[p[1]] + 2     # high half
                reads.update((fld[p[1]] + 2, fld[p[1]] + 3))
            continue
        if m == 'sll' and p[2] == '0x10' and p[1] in fld:
            sh[p[0]] = fld[p[1]]; fld.pop(p[0], None); continue
        if m == 'addu':
            a1, a2 = p[1], p[2]
            if a1 in al and a2 in s16:
                jumps.append((s16[a2], al[a1])); al.pop(p[0], None); continue
            if a2 in al and a1 in s16:
                jumps.append((s16[a1], al[a2])); al.pop(p[0], None); continue
        if m == 'sw' and mm and mm.group(2) == '$t0' and p[0] in al:
            if mm.group(1) == '0x14':
                pcst.append(al[p[0]])
            else:
                other.append((mm.group(1), al[p[0]]))
            continue
        if m == 'jal':
            continue
        if p and p[0] in al and m not in ('sw', 'sb', 'sh', 'beq', 'bne', 'beqz', 'bnez', 'bgez', 'bltz', 'j', 'jr'):
            al.pop(p[0], None)
    return pcst, jumps, other, sorted(reads)


if __name__ == '__main__':
    sel = [int(a, 16) for a in sys.argv[1:]] or range(N)
    for op in sel:
        pcst, jumps, other, reads = scan(op)
        print('%02X %08X pc=%s jumps(field,base)=%s ctx=%s reads=%s' % (op, hs[op], pcst, jumps, other, reads))
