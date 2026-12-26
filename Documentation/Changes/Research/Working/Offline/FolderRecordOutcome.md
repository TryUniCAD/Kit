# Folder record outcome

The offline queue held 18 folder gaps for an owner, with the reason "no design intent
is carried by this folder record". Nothing had been read to support that. The choice
came from the folder name or class alone. For three of the 18 it was wrong.

A folder gap is now queued as `read_folder_record`. `DecisionWorker.py` reads each record
through the typed walk and compares every field with an unused folder.

## Outcomes

| Record | Outcome |
| --- | --- |
| Equals an unused folder in every part | `completed`. The report says `set_aside` and "not decoded" |
| Stores any other value, name, member or reference | `waiting_evidence`. The report names the values |
| Not found, or a part is refused | `waiting_evidence`. The report names the part |

A set aside gap needs no owner while its parts stay the same. It does not count as an
accepted capability. A new part is new work and is read again.

`FolderRecords.py` holds the comparison. Only the native id and the save stamps may
differ: the update stamp, the change time, the rebuild time and the application versions.
An unknown class, a new field or a lost field counts as stored content.

## Result on the live gaps

Reader `446cca26639929acee86d5f0dc89e383b382703e`, 32 parts, 21 designs, through the queue
in a separate store:

| Folder gaps | Records | Outcome |
| --- | ---: | --- |
| Comments, Favorites, History, Selection Sets, Sensors, Design Binder, Markups, Equations, Solid Bodies, Surface Bodies, Materials | 32 each | Set aside |
| Annotations, Notes, Notes end tag | 32 each | Set aside. Annotations lists only the two fixed Notes markers |
| Exploded Views | 32 | Set aside. The record is `moPrtExplViewManager_c` in `Config-0` |
| Lights and Cameras | 32 | Held. The record is `moEnvFolder_c` and lists four lights |
| Ambient | 32 | Held. It stores numbers such as 0.5 and 16777215, which look like an intensity and a colour |
| Directional | 96 | Held. Each light also stores a unit vector, which looks like its direction |

The lights equal the standard scene in all 32 parts, but they are stored values, so
the reader must publish them. [Where the light records are](../../../../Gotchas/Research/Readers/Records/SceneRecordsLiveInConfig.md)

## Missing evidence for the lights

Field meanings need one saved edit each: ambient intensity, light colour, light on or off,
direct brightness, specular value, and light direction. One save with a camera is also needed.
The corpus already holds saves with one and two directional lights.

## Use

Add the `DecisionWorker.py` command under a fifth key, `read_folder_record`, in `workers`
of the gap configuration. Use the same arguments as
[the other four keys](OfflineDecisionWorker.md#use). Without the key these gaps show
`waiting_configuration`.

The worker needs a reader whose `ReadConfigMut` accepts `ReadSource`. Reader
`1a79a30326a9d241f4a913b9d3ac23ccf77114a8` does not, so every folder gap is held there.
Readers `439623a7d7`, `446cca2663` and `bdc3710858` do. The folder sections of
`CheckDecisions.py` need such a reader and a ranking made with it.

## Evidence

- All fields other than the stamps have one value in the 32 live parts.
- They also have that value in 580 retained capture saves of many recipes. No save there uses
  one of these folders.
- In 291 unreserved corpus parts, four history folders hold items, and light folders hold two,
  three or four lights. The comparison reports each as stored content. In 14 corpus parts the body
  folders have 0 in field `f360`, not 1. Such a record is held.
- All 18 gaps ran through `GapProgress.py`: 15 `completed`, 3 `waiting_evidence`.
- Reader `bdc37108587331ab192e7eea07d06f5be0653eef` gives the same result for every folder record of the 32 parts. It was compared
  directly. The queue refuses a reader that differs from the ranking, so a new ranking is needed first.
- `CheckDecisions.py` queues four of these gaps, three without content and one with. It also changes a folder name, two fields
  and removes one field, and requires each change to be reported.

## Limitations

- "Unused" is proven for these records only. Solid Bodies stores no members although the
  parts have bodies, so membership must come from elsewhere.
- Several constants have no known name. They are equal in every save, which shows that they do
  not vary with a design. It does not show what they mean.
- No save with a comment, material, sensor, equation, selection set, favourite or markup was
  available. A folder in use has been seen only for history and lights.
- A renamed or translated folder is held, because the name is compared too.
