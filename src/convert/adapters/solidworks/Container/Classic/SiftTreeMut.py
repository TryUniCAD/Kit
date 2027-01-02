# equal weights and depths must retain classic heap ordering to reproduce measured archives
def SiftTreeMut(Queue: list[int], Ranks: list[tuple[int, int]], Start: int) -> None:
    Parent = Start
    while (Child := 2 * Parent + 1) < len(Queue):
        Right = Child + 1
        if Right < len(Queue) and Ranks[Queue[Right]] <= Ranks[Queue[Child]]:
            Child = Right
        if Ranks[Queue[Parent]] <= Ranks[Queue[Child]]:
            break
        Queue[Parent], Queue[Child] = Queue[Child], Queue[Parent]
        Parent = Child
