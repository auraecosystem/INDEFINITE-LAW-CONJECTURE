# Scheme finite-instance harness

This directory contains a small R7RS Scheme harness for finite experiments about language verifiers and reductions.

Run with Guile 3:

    guile --r7rs scheme/test-harness.scm

The harness uses explicit language records, certificate-length bounds, cooperative fuel accounting, finite Karp-reduction checks, witness lifting, and explicit oracle fixtures. Fuel exhaustion is reported as indeterminate, never as a NO answer.

Fuel is cooperative. A verifier must call consume! for every abstract step. It cannot interrupt a verifier that loops without consuming fuel; run untrusted computations in a process with an OS-level timeout. Finite tests do not establish asymptotic polynomial time, NP-hardness, or P-versus-NP separation.
