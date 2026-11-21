# Bounded scalar-kernel profile

Registered after the accepted scalar reference, before profiling execution.

Question: which costs occur inside the repeated scalar gap-map evaluation?
Use the same pinned IsoME code, spectrum, cutoff conversion, and 15.53125 K grid.
Use the native initial flat BCS gap and full Coulomb ramp weight 1.
Do not run the nonlinear solver or alter any accepted numerical output.
This input represents an operator evaluation, not the final converged gap shape.

Warm the exact function once.
Measure one call's allocated bytes, then time 50 repeated calls.
Collect a sampling profile over 200 additional repeated calls.
Retain numerical dimensions, parameters, sample output, and the profiler report.
Do not interpret allocated bytes as resident memory.
Do not infer end-to-end speed improvement from this kernel measurement.

Use one supervised run with 180 seconds of checked command time.
Use the existing reviewed process helper with its Mach continuous clock binding.
Use the existing 64 MiB polled output threshold and advisory memory policy.
Preserve a failed attempt without automatic retries.
Record the Julia script and input manifest hashes before launch.
This profile is not a second material transition calculation.
