from convert.adapters.solidworks.Container.Classic.FitTreeLengths import FitTreeLengths
from convert.adapters.solidworks.Container.Classic.SiftTreeMut import SiftTreeMut


# reproducible deflate blocks need the same huffman lengths even for sparse alphabets and tied subtrees
def TreeLengths(Frequencies: tuple[int, ...], Limit: int) -> tuple[int, ...]:
    if not 1 <= Limit <= 15 or any(Weight < 0 for Weight in Frequencies):
        raise ValueError("invalid deflate code length limit or symbol frequency")
    Queue = [Index for Index, Weight in enumerate(Frequencies) if Weight]
    while len(Queue) < 2:
        Highest = max(Queue, default=-1)
        Queue.append(Highest + 1 if Highest < 2 else 0)
    if len(Queue) > 1 << Limit:
        raise ValueError("deflate alphabet cannot fit the code length limit")
    Width = max(Queue) + 1
    if len(Queue) == 2:
        return tuple(int(Index in Queue) for Index in range(Width))
    Ranks = [(Weight, 0) for Weight in Frequencies[:Width]]
    for Start in reversed(range(len(Queue) // 2)):
        SiftTreeMut(Queue, Ranks, Start)
    Pairs: list[tuple[int, int]] = []
    while len(Queue) > 1:
        First = Queue[0]
        Queue[0] = Queue.pop()
        SiftTreeMut(Queue, Ranks, 0)
        Second = Queue[0]
        Pairs.append((First, Second))
        Weight = Ranks[First][0] + Ranks[Second][0]
        Height = 1 + max(Ranks[First][1], Ranks[Second][1])
        Queue[0] = len(Ranks)
        Ranks.append((Weight, Height))
        SiftTreeMut(Queue, Ranks, 0)
    return FitTreeLengths(Pairs, Width, Limit)
