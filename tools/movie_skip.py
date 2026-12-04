"""Allow Start to skip a STR movie on its first or any later viewing."""
import struct

from masm import assemble
from vwf import EXE_BASE


def patch_exe(exe):
    """Route a fresh Start press to the game's existing STR stop path."""
    site = 0x8001C568
    stock = struct.pack('<6I', 0x9529E924, 0x910A0007, 0x31290008,
                        0x11200004, 0x314A0001, 0x11400002)
    offset = site - EXE_BASE + 0x800
    if exe[offset:offset + len(stock)] != stock:
        raise ValueError('Unexpected STR skip check in the retail executable')

    # The VBlank handler has just polled both controllers. Use pad 1's
    # pressed bits and fall through to the retail stop flag at 0x8001C580.
    replacement, _ = assemble('''
        lhu     t1, -0x16DA(t1)
        nop
        andi    t1, t1, 8
        beqz    t1, 0x8001C588
        nop
        nop
    ''', base=site)
    return (exe[:offset] + replacement + exe[offset + len(stock):],
            [(site, len(replacement), 'Start skips STR movies on first and repeat viewings')])
