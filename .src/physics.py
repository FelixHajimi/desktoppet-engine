import logging

from .common.modules import Logger, PetConfig, RunningState
from .common.state import state

L = Logger(logging.getLogger(__name__))
T = state.translater


def step(
    v: RunningState,
    pet_config: PetConfig,
    left_edge: int,
    right_edge: int,
    top_edge: int,
    bottom_edge: int,
):
    for mapping in (pet_config.elasticity, pet_config.friction):
        for side in ("top", "bottom", "left", "right"):
            mapping[side] = mapping.get(side, 0)

    v.velocity[0] += pet_config.acceleration[0]
    v.velocity[1] += pet_config.acceleration[1]

    if -v.velocity[0] > v.position[0] - left_edge:
        v.velocity[0] = (-v.velocity[0]) * (pet_config.elasticity["left"] / 100)
        v.position[0] = left_edge
    elif v.velocity[0] > right_edge - (v.position[0] + pet_config.pet_size[0]):
        v.velocity[0] = (-v.velocity[0]) * (pet_config.elasticity["right"] / 100)
        v.position[0] = right_edge - pet_config.pet_size[0]
    elif -v.velocity[1] > v.position[1] - top_edge:
        v.velocity[1] = (-v.velocity[1]) * (pet_config.elasticity["top"] / 100)
        v.position[1] = top_edge
    elif v.velocity[1] > bottom_edge - (v.position[1] + pet_config.pet_size[1]):
        v.velocity[1] = (-v.velocity[1]) * (pet_config.elasticity["bottom"] / 100)
        v.position[1] = bottom_edge - pet_config.pet_size[1]

    if v.position[0] == left_edge:
        if abs(v.velocity[1]) < pet_config.friction["left"]:
            v.velocity[1] = 0
        else:
            v.velocity[1] += pet_config.friction["left"] * ((-1) ** (v.velocity[1] > 0))
    elif v.position[0] == right_edge - pet_config.pet_size[0]:
        if abs(v.velocity[1]) < pet_config.friction["right"]:
            v.velocity[1] = 0
        else:
            v.velocity[1] += pet_config.friction["right"] * (
                (-1) ** (v.velocity[1] > 0)
            )
    if v.position[1] == top_edge:
        if abs(v.velocity[0]) < pet_config.friction["top"]:
            v.velocity[0] = 0
        else:
            v.velocity[0] += pet_config.friction["top"] * ((-1) ** (v.velocity[0] > 0))
    elif v.position[1] == bottom_edge - pet_config.pet_size[1]:
        if abs(v.velocity[0]) < pet_config.friction["bottom"]:
            v.velocity[0] = 0
        else:
            v.velocity[0] += pet_config.friction["bottom"] * (
                (-1) ** (v.velocity[0] > 0)
            )

    v.velocity = [round(num, 3) for num in v.velocity]
    v.position[0] += v.velocity[0]
    v.position[1] += v.velocity[1]

    if not all(
        abs(value) != float("inf") for value in list(v.position) + list(v.velocity)
    ):
        L.ex(T, "lg.ph.bad", position=v.position, velocity=v.velocity)
        v.position = [0, 0]
        v.velocity = [0, 0]
