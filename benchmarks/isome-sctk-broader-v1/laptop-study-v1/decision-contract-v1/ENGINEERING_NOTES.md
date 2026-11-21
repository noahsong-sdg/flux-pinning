# Interface fixes

## Missing outer receipt

The first interface draft checked each arm but ignored the outer completion receipt.
The reader could therefore accept intact arm files from an incomplete study.
In simple terms, completed pieces did not prove that the complete job passed.

The interface now requires the outer accepted status, phase, and source pins.
It also joins the embedded arm receipts to the actual arm receipts.
Tests cover a missing receipt, failed status, stale sources, and changed arm data.
This fix reuses existing evidence. A new status system would duplicate the runner.
The solver, reader, and acceptance criteria remain unchanged.

## Cancellation

The first draft used a blocking subprocess call without signal forwarding.
SIGTERM could stop the interface while its controller continued.
In simple terms, stopping the front door did not stop the calculation behind it.

The interface now forwards SIGINT and SIGTERM to the owned controller.
It waits for that controller to clean up Julia and exit.
Handlers are installed before process creation.
A signal during process creation is recorded and forwarded after creation completes.
This closes the startup interval where cancellation could otherwise be lost.
Original handlers are restored even if process creation fails.

One test signals a harmless running controller and checks cleanup and process exit.
Another test delivers SIGTERM before process assignment and checks replay and waiting.
This fix keeps process ownership in the existing bounded controller.
A second Julia supervisor would add competing ownership and more failure paths.
