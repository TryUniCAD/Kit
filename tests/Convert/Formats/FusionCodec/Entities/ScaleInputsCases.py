# new native captures independently vary a live user parameter and retain exact input identities
KNewScaleInputs = (
    (
        "re/CadCampaign20261204/FusionNative/Inputs/ScaleBodyBaseline.f3d",
        "e3bc3302e11939165efdcb725ac9f78ce9ef930a399d874e1f66a02871a7e72d",
    ),
    (
        "re/CadCampaign20261204/FusionNative/Inputs/ScaleBodyEditScaleFactor.f3d",
        "c7a96d3a1d182656042e3bec314c9dc2e2373dbe7823dd288f28f1b964872ae8",
    ),
)

# legacy controls cover nonuniform factors and distinct selected bodies and reference points
KOldScaleInputs = (
    (
        "re/Fusion/Study/tools-fda3948848f4/Scale.f3d",
        "49a726d8dfa9590ba350ac13fe823bf1368d1dc31b4a5a5653de47aeb1b35646",
    ),
    (
        "re/Fusion/Study/bodymodes-df9b7113539f/scale_uniform.f3d",
        "98a75221dd3b44c233f2e7feb142d25042340863030152e5a4b87b23d233ad04",
    ),
    (
        "re/Fusion/Study/bodymodes-df9b7113539f/scale_nonuniform.f3d",
        "31974211d9b6ff0ec899c208f04ba57a1a84ca405b04b58eac7d969164ea74cb",
    ),
    (
        "re/Fusion/Study/bodymodes-d696a14d5f0b/scale_holdout.f3d",
        "30863518ee8fc889e1f08a57c5b2a50d04806f45a0841713249af155c9ec6735",
    ),
    (
        "re/Fusion/Study/bodyselections-62e42366c722/scale_two_bodies_point.f3d",
        "102cd32ea5fd1322f8cd404928d91004bbfed0169ec315c6c460c8a9cc42c30d",
    ),
    (
        "re/Fusion/Study/scaleshellinputs-97ef1cfd19e4/scale_construction_point.f3d",
        "df4dd93a0da0fa957d92e9c2fe90fd0eab1ac9b3bc8d23272da3fd9d098a0957",
    ),
)

# both capture generations must exercise the same complete archive reader and emitter boundary
KScaleInputs = KNewScaleInputs + KOldScaleInputs
