# A doubled point-line gap does not prove a diameter mode

## Expectation

A point-line scalar that is twice the measured gap may appear sufficient to divide the value by two and bind its operands.

## Actual behavior

The [inline declaration survey](../../../../re/solidworks/records/PointLineModeSurvey.md) found a separate word shared by several such samples, but its meaning and owner are not established. Geometry agreement and a repeated byte pattern do not distinguish a diameter flag from another mode or a dependent value.

## Workaround

Keep these operands unresolved until a one-factor control and loader analysis establish the field and the behavior on held-out inputs. Preserve the native scalar and its provenance.
