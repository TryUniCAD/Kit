# Continuous SOLIDWORKS catalogue runs and desktop batches

Start the SOLIDWORKS catalogue programme with a trusted checkout, a pinned catalogue, and a new output directory outside the checkout.

```powershell
kit run --root $checkout solidworks --programme --directory $run --catalogue $catalogue --solidworks-sha256 $catalogueHash
```

The programme starts draining the active catalogue chunk after 3600 seconds. A chunk can finish early when the scheduler runs out of eligible work, or run longer while active jobs finish. The next chunk resumes the same catalogue ledger with its prerequisites, worker results, and receipts. The existing catalogue options configure native workers, authoring, resources, and offline worker limits.

```powershell
kit run --root $checkout solidworks --programme --directory $run --pause
kit run --root $checkout solidworks --programme --directory $run --resume
kit run --root $checkout solidworks --programme --directory $run --stop
```

Pause and stop drain active operations and prevent the programme from starting another chunk. Pause can be resumed with the original checkout and run directory. Stop closes that programme. Completed coverage, a failed chunk, or repeated early completion without progress also ends the run. The programme directory contains each chunk's receipt and a hashed copy of its authenticated catalogue report. Resume recovers the latest sealed receipt if the process stopped before updating the current status. The live worker logs and ledger are in its `Catalogue` subdirectory.

The same CLI can start an independent desktop reader/writer batch using source, template, and depth arguments.

```powershell
kit run --root $checkout solidworks --source $source --template $template --output $output --depth-mm 2.37 --depth-mm 3.83
```

The desktop batch starts with six native slots, one builder, up to 24 trials in a wave, 12 files per builder, 16 per editor and 24 per fresh verifier. It uses streamed preparation, phased reopen, source caching and recovery recording for new batches. Resource admission checks CPU, physical memory and Windows commit headroom. Explicit batch options override these starting values. The equivalent `kit research --root CHECKOUT encoder-round-trip solidworks-batch` command is also available.

The catalogue uses its existing native evidence and verification paths. The encoder round-trip batch independently supports pinned writer-generated SOLIDWORKS parts within its measured extrusion cohort. Its benchmark receipts cover that cohort. See the [desktop batch command](../SolidworksDesktopReaderWriterBatch.md) and [catalogue setup](../../../../Tasks/ResearchCommandLine.md#run-a-cad-catalogue-with-optional-advice).
