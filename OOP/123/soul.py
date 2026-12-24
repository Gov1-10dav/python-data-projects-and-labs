from typing import List, Union

def closet_to_zero(lst: List[Union[int, float]]) -> Union[int, float]:
    if not isinstance(lst, list):
        raise TypeError("входной аргумент должен быть списком")
    if not lst:
        raise ValueError("список не должен быть пустым")
    return min(lst, key=abs)