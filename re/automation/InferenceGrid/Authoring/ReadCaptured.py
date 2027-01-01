def ReadCaptured(content, *, source_format, strict, include_brep, include_tessellation):
    from convert.adapters.base.ReadOptions import ReadOptions

    if source_format == 'solidworks.sldprt':
        from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
        reader = SldprtAdapter()
    elif source_format == 'fusion.f3d':
        from convert.adapters.Fusion.Adapter import FusionReader
        reader = FusionReader()
    else:
        raise ValueError('unsupported retained capture format')
    document = reader.read(content, ReadOptions(strict=strict, include_brep=include_brep,
                                              include_tessellation=include_tessellation))
    document.assert_valid()
    return document
