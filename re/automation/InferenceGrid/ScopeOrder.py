from graphlib import TopologicalSorter

from InferenceGrid.ScopeDependencies import ScopeDependencies


def OrderScopes(Catalogues, Scopes):
    return list(TopologicalSorter(ScopeDependencies(Catalogues, Scopes)).static_order())
