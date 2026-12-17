# Counted angular endpoints

Run the pinned SOLIDWORKS reader as usual. Inspect the sketch constraint
references and directed line endpoints in document.json. The reader now
checks the native point slots against both angular values before allowing
an inferred rectangle to claim those edges. A conflicting rectangle loses
its generated horizontal, vertical and coincidence constraints.

Across 58 retained parts, five sketches changed. Eight more directed turns
matched the authored values and 40 inferred constraints were removed.
Two CLI checks passed. Six mutations of the scalar, handles, class and order
prevented binding the original pair. Eight of 53 angles remain unresolved.
The paired cap read still has 104 findings and exits 3. Native acceptance
remains open.
