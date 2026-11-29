Draft paper. Build inside Podman:

    podman build -t soup-tex tex
    podman run --rm -v "$PWD/tex:/tex" soup-tex

Use `make -B` (`podman run --rm -v "$PWD/tex:/tex" soup-tex make -B`): plain `make` can skip a rebuild when the
source changed within the same second.

Every number in the draft comes from `REPORT.md` (and through it from a script). The page budget, narrative and
style rules are in `STYLE.md`: 7 pages or fewer, and since 29 Nov 2026 there is no reserve left, so every addition
names what it displaces. The `\pending{...}` macro is still defined but no section uses it.
