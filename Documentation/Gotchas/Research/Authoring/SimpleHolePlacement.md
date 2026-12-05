# Simple-hole placement belongs to its face selection

Expectation: the hole creation call accepts its center coordinates or consumes an
arbitrary independent circle sketch.

Actual API contract: SimpleHole2 takes diameter, termination and feature options;
its position comes from the selected face's selection point. The official
[face-selection example](https://help.solidworks.com/2024/English/api/sldworksapi/Insert_Sketch_Text_and_Hole_Example_CSharp.htm)
sets that point through selection data before creating the feature.

Workaround: derive a unique support face from the generated semantic seed and set
the declared model-space point explicitly. Then inspect and dimension the actual
owned native profile. A separate unused circle or a generic cut does not prove a
parametric typed hole. Native evidence must refuse missing/ambiguous support and
unproved actual profile ownership or driving coordinates; the compiler pass alone
does not establish those runtime facts.
