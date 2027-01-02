# Native collector dependencies

The plane owner compiles the shared catalogue sources. Those sources import the constants assembly and call reference geometry helpers.
The original plane launcher included the main interop assembly and the programs directory alone.
Keep both reference source files and the adjacent constants assembly in the compiler inputs, as in the catalogue launcher.
Compare [the owner launcher](../../../../re/automation/InferenceGrid/BuilderDevelopment/NativePlane/RunPlane.ps1) with [the catalogue launcher](../../../../re/automation/CaptureTools/Catalogue/SolidWorks/RunSolidWorks.ps1).
Keep licensed assemblies outside the checkout.
