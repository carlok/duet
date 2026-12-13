"""Exhaustive census of level-0 synergy over every pair of laws (post-close addendum, PREREGISTRATION.md "Pairs").

For each pair {A, B} of the 71,369 laws, over the 12,509 base probes:
    M(A,B)  probes satisfying A and B (all of them, as soup.core.Corpus.implied uses);
    I(A,B)  laws true on every probe of M(A,B);
    E(A,B)  I(A,B) minus (I(A) | I(B)): the guessed emergent laws, soup.core.Corpus.emergent([A, B]).
A pair with no non-degenerate probe in M (soup.data.NONDEG) is a collapse and gets no E.

Modules:
    prep    (Mac, needs soup.data) the arrays in work/pairs/bundle.npz, LSB-first uint32 words, probes renumbered
            by the number of laws they satisfy, fewest first;
    ref     (numba, bundle only) the CPU reference for one pair, and I(A) for every law;
    gates   (Mac) expected outputs from duet's own Corpus for the validation gates;
    kernel  (CuPy, on the GPU pod) the pair kernel;
    run     (GPU pod) benchmark, gates and the full sweep, writing work/pairs/out/.
"""
