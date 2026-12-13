"""Pair census: the GPU kernels (CuPy raw kernels), one law A at a time.

For a fixed A, the probes of Mod(A) (|Mod(A)| = nA, ascending in the bundle's probe order) become a local index space
of WA = ceil(nA / 32) words. build_R writes R[L] = Mod(L) restricted to Mod(A), for every law L. Then for B > A:
    m_loc = R[B]                       (M(A,B) in local bits: no read of LM[B] is needed);
    |M| = popc(m_loc), the non-degenerate and size bits from local masks;
    M = Mod(A) iff |M| = nA, M = Mod(B) iff |M| = |Mod(B)|: class 2 at once (I(A,B) is I(A) or I(B));
    p1 = Mod(A)[first bit of m_loc], the sparsest probe of M; the candidates are the laws of p1;
    L is in I(A,B) iff L is in I(A) (a bit of A's row of I, in shared memory) or m_loc is a subset of R[L];
    L is in E iff it is in I(A,B) and in neither I(A) nor I(B).
This is ref.pair_core with the subset test moved into the local space; the outputs must agree field by field.
"""
import cupy as cp
import numpy as np

NMCAP = 16383       # |M| saturates here in the packed word (14 bits); the class logic uses the exact count
SHM_DEFAULT = 48 * 1024

SRC = r'''
typedef unsigned int u32;
typedef unsigned long long u64;
#define NMCAP 16383
#define FULL 0xffffffffu

extern "C" __global__ void build_R(const u32* __restrict__ PMw, const int LW, const int* __restrict__ modA,
                                   const int nA, u32* __restrict__ R, const int NL)
{
    int L = blockIdx.x * blockDim.x + threadIdx.x;
    if (L >= NL) return;
    const int WA = (nA + 31) >> 5;
    const int lw = L >> 5;
    const u32 sh = L & 31;
    u32* out = R + (size_t)L * WA;
    for (int c = 0; c < WA; ++c) {
        u32 acc = 0;
        const int j0 = c << 5;
        const int j1 = min(nA, j0 + 32);
        for (int j = j0; j < j1; ++j) {
            u32 w = __ldg(PMw + (size_t)__ldg(modA + j) * LW + lw);
            acc |= ((w >> sh) & 1u) << (j - j0);
        }
        out[c] = acc;
    }
}

extern "C" __global__ void pairs(
    const int A, const int nA, const int* __restrict__ modA, const u32* __restrict__ R,
    const u32* __restrict__ Iw, const int LW, const u32* __restrict__ ND, const u32* __restrict__ SZ, const int PW,
    const int* __restrict__ popLM, const long long* __restrict__ s_ptr, const int* __restrict__ s_idx,
    const u64* __restrict__ HL, const unsigned char* __restrict__ lflag, const unsigned char* __restrict__ ptab,
    const int* __restrict__ Blist, const int nB, const long long pbase,
    u32* __restrict__ packed, u64* __restrict__ hsh, u64* __restrict__ aux,
    u32* __restrict__ cnt, u64* __restrict__ firstp, u64* __restrict__ lastp, const int NL,
    const long long* __restrict__ Eoff, int* __restrict__ Efill, int* __restrict__ Eout)
{
    extern __shared__ u32 smem[];
    u32* IA = smem;                    // LW words: A's row of I
    const int WA = (nA + 31) >> 5;      // local words; also the stride of the shared arrays below
    u32* NDl = IA + LW;                // WA
    u32* SZl = NDl + WA;               // 5 * WA
    u32* Msh = SZl + 5 * WA;           // nwarps * WA
    const int tid = threadIdx.x, lane = tid & 31, warp = tid >> 5, nwarps = blockDim.x >> 5;
    const u32* IArow = Iw + (size_t)A * LW;
    for (int i = tid; i < LW; i += blockDim.x) IA[i] = IArow[i];
    for (int c = warp; c < WA; c += nwarps) {
        const int j = (c << 5) + lane;
        const int p = (j < nA) ? modA[j] : 0;
        const bool v = j < nA;
        const u32 bnd = __ballot_sync(FULL, v && ((ND[p >> 5] >> (p & 31)) & 1u));
        if (lane == 0) NDl[c] = bnd;
        for (int s = 0; s < 5; ++s) {
            const u32 b = __ballot_sync(FULL, v && ((SZ[s * PW + (p >> 5)] >> (p & 31)) & 1u));
            if (lane == 0) SZl[s * WA + c] = b;
        }
    }
    __syncthreads();
    u32* m = Msh + warp * WA;
    const int tA = lflag[A] >> 5;
    const int gw = blockIdx.x * nwarps + warp, stride = gridDim.x * nwarps;
    for (int i = gw; i < nB; i += stride) {
        const int B = Blist ? Blist[i] : (A + 1 + i);
        const long long pidx = pbase + i;
        u32 pk = 0; u64 hh = 0, ax = 0;
        const int pB = popLM[B];
        if (pB > 0) {
            const u32* RB = R + (size_t)B * WA;
            int nm = 0, nnd = 0, firstc = 0x7fffffff; u32 szm = 0;
            for (int c = lane; c < WA; c += 32) {
                const u32 x = RB[c];
                m[c] = x;
                nm += __popc(x);
                nnd += __popc(x & NDl[c]);
                for (int s = 0; s < 5; ++s) if (x & SZl[s * WA + c]) szm |= 1u << s;
                if (x != 0u && c < firstc) firstc = c;
            }
            for (int o = 16; o; o >>= 1) {
                nm += __shfl_xor_sync(FULL, nm, o);
                nnd += __shfl_xor_sync(FULL, nnd, o);
                szm |= __shfl_xor_sync(FULL, szm, o);
                firstc = min(firstc, __shfl_xor_sync(FULL, firstc, o));
            }
            __syncwarp();
            pk = (u32)min(nm, NMCAP) | (nnd > 0 ? 0x80000000u : 0u);
            if (nm > 0 && nnd > 0 && nm != nA && nm != pB) {
                const int p1 = modA[(firstc << 5) + (__ffs(m[firstc]) - 1)];
                const int w0 = firstc;
                const long long k0 = s_ptr[p1], k1 = s_ptr[p1 + 1];
                const u32* IB = Iw + (size_t)B * LW;
                const int pt = ptab[tA * 4 + (lflag[B] >> 5)];
                int nI = 0, nE = 0, nEb = 0, n4 = 0, mo = 0, dfl = 0; u64 h = 0;
                for (long long k = k0 + lane; k < k1; k += 32) {
                    const int L = s_idx[k];
                    bool mem = (IA[L >> 5] >> (L & 31)) & 1u;
                    bool inE = false;
                    if (!mem) {
                        const u32* RL = R + (size_t)L * WA;
                        bool ok = true;
                        for (int c = w0; c < WA; ++c) if (m[c] & ~__ldg(RL + c)) { ok = false; break; }
                        if (ok) { mem = true; inE = !((IB[L >> 5] >> (L & 31)) & 1u); }
                    }
                    if (mem) {
                        nI++; h += HL[L];
                        if (lflag[L] & 2) dfl = 1;
                    }
                    if (inE) {
                        const int f = lflag[L];
                        const int o = (f >> 2) & 7;
                        nE++; if (f & 1) nEb++; if (o == 4) n4++; if (o > mo) mo = o;
                        atomicAdd(cnt + (size_t)pt * NL + L, 1u);
                        atomicMin(firstp + L, (u64)pidx);
                        atomicMax(lastp + L, (u64)pidx);
                        if (Eoff) { const int q = atomicAdd(Efill + i, 1); Eout[Eoff[i] + q] = L; }
                    }
                }
                for (int o = 16; o; o >>= 1) {
                    nI += __shfl_xor_sync(FULL, nI, o);
                    nE += __shfl_xor_sync(FULL, nE, o);
                    nEb += __shfl_xor_sync(FULL, nEb, o);
                    n4 += __shfl_xor_sync(FULL, n4, o);
                    mo = max(mo, __shfl_xor_sync(FULL, mo, o));
                    dfl |= __shfl_xor_sync(FULL, dfl, o);
                    h += __shfl_xor_sync(FULL, h, o);
                }
                pk |= (u32)nE << 14;
                if (nE > 0) {
                    hh = h;
                    ax = (u64)nI | ((u64)nEb << 17) | ((u64)n4 << 34) | ((u64)mo << 51) | ((u64)dfl << 54) |
                         ((u64)szm << 55);
                }
            }
        }
        if (lane == 0) { packed[i] = pk; hsh[i] = hh; aux[i] = ax; }
        __syncwarp();
    }
}
'''

PTAB = np.zeros(16, np.uint8)
for _a in range(4):
    for _b in range(4):
        _lo, _hi = min(_a, _b), max(_a, _b)
        PTAB[_a * 4 + _b] = _lo * 4 - _lo * (_lo - 1) // 2 + (_hi - _lo)


class Engine:
    """The bundle on the GPU; run(A, ...) does one law's row of pairs (or a list of B's)."""

    def __init__(self, bundle, I, HL, threads=256, blocks=1024):
        self.mod = cp.RawModule(code=SRC)
        self.kb = self.mod.get_function('build_R')
        self.kp = self.mod.get_function('pairs')
        b = bundle
        self.NL, self.PW = b['LMw'].shape
        self.LW = I.shape[1]
        self.g = {k: cp.asarray(v) for k, v in dict(
            PMw=b['PMw'], I=I, ND=b['ND'], SZ=np.ascontiguousarray(b['SZ']), popLM=b['popLM'].astype(np.int32),
            s_ptr=b['s_ptr'].astype(np.int64), s_idx=b['s_idx'].astype(np.int32), HL=HL,
            mod_idx=b['mod_idx'].astype(np.int32), ptab=PTAB,
            lflag=(b['bridge'].astype(np.uint8) | (b['defn'].astype(np.uint8) << 1) |
                   (b['order'].astype(np.uint8) << 2) | (b['ltype'].astype(np.uint8) << 5))).items()}
        self.mod_ptr = b['mod_ptr']
        self.popLM = b['popLM']
        self.WAmax = (int(self.popLM.max()) + 31) // 32         # widest local space (law 0 holds in every probe)
        self.R = cp.zeros(self.NL * self.WAmax, cp.uint32)
        self.cnt = cp.zeros(10 * self.NL, cp.uint32)
        self.first = cp.full(self.NL, np.uint64(0x7FFFFFFFFFFFFFFF), cp.uint64)
        self.last = cp.zeros(self.NL, cp.uint64)
        self.threads, self.blocks = threads, blocks
        self.nwarps = threads // 32
        self.shm_max = SHM_DEFAULT
        if 4 * (self.LW + (6 + self.nwarps) * self.WAmax) > SHM_DEFAULT:        # opt in to more (99 KB on a 4090)
            self.shm_max = int(cp.cuda.Device().attributes['MaxSharedMemoryPerBlockOptin'])
            self.kp.max_dynamic_shared_size_bytes = self.shm_max
        if self.shm_max // 4 - self.LW - 7 * self.WAmax < 0:
            raise ValueError(f'local space of {self.WAmax} words does not fit in {self.shm_max} bytes of shared memory')
        self.null = cp.zeros(1, cp.int64)

    def shape(self, nA):
        """Warps per block and shared bytes for a row: as many warps as fit, at most threads // 32. Every warp does
        whole pairs, so the outputs do not depend on the choice."""
        WA = (nA + 31) // 32
        nw = max(1, min(self.nwarps, (self.shm_max // 4 - self.LW - 6 * WA) // max(1, WA)))
        return nw, 4 * (self.LW + (6 + nw) * WA)

    def run(self, A, nB, pbase, packed, hsh, aux, Blist=None, cnt=None, first=None, last=None, Eoff=None, Efill=None,
            Eout=None):
        nA = int(self.popLM[A])
        g = self.g
        modA = g['mod_idx'][int(self.mod_ptr[A]):int(self.mod_ptr[A + 1])]
        if nA == 0 or nB == 0:
            return False
        self.kb(((self.NL + 255) // 256,), (256,), (g['PMw'], np.int32(self.LW), modA, np.int32(nA), self.R,
                                                    np.int32(self.NL)))
        nw, shm = self.shape(nA)
        nblk = max(1, min(self.blocks, (nB + nw - 1) // nw))
        z = np.uint64(0)
        self.kp((nblk,), (32 * nw,),
                (np.int32(A), np.int32(nA), modA, self.R, g['I'], np.int32(self.LW), g['ND'], g['SZ'],
                 np.int32(self.PW), g['popLM'], g['s_ptr'], g['s_idx'], g['HL'], g['lflag'], g['ptab'],
                 Blist if Blist is not None else z, np.int32(nB), np.int64(pbase), packed, hsh, aux,
                 cnt if cnt is not None else self.cnt, first if first is not None else self.first,
                 last if last is not None else self.last, np.int32(self.NL),
                 Eoff if Eoff is not None else z, Efill if Efill is not None else z, Eout if Eout is not None else z),
                shared_mem=shm)
        return True
