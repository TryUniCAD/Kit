# A live response can cross a review spending threshold

[The controlled run](https://github.com/TryUniCAD/Kit/actions/runs/46471581361) stopped
at $0.255783600 with a $0.25 threshold because provider usage arrives after responses.
Polling faster does not expose tokens for a response still in flight.

Stop at the $0.20 target and retain a $0.25 reservation to leave headroom below the
requested $0.30 maximum. Response boundaries cannot guarantee an exact monetary cap.
Keep broad admission disabled until the revised guard passes a controlled hosted test.
