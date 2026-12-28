# Scalar overlap can change after a freeze

A retained frozen record identifies the training inventory at freeze
time. Querying the current exposure table by worker alone can include
training that arrived later. In a synthetic replay, a direct query against
the later store gave two matches for a baseline that had only one.

Run the [scalar comparison](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/CompareScalarTraining.md)
with independently pinned inputs. It checks the complete active training
sets before counting exact archive tokens. The old baseline paired with
the newer rows returned exit 3 and empty stdout. The newer baseline
reproduced both matches.

Use exact owner spelling. A synthetic case-insensitive owner column
allowed a differently cased owner to match the training query while
a separate exact comparison excluded it. The diagnostic refuses this
disagreement and derives both aggregate counts from the same rows.
