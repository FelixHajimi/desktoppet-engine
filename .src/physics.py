import logging

from .common.modules import PetConfig, Variable
from .common.state import state


def step(
    v: Variable,
    pet_config: PetConfig,
    left_edge: int,
    right_edge: int,
    top_edge: int,
    bottom_edge: int,
):
    logger = logging.getLogger(__name__)
    for _dict in (pet_config.elasticity, pet_config.friction):
        for key in ("top", "bottom", "left", "right"):
            _dict[key] = _dict.get(key, 0)

    v.motion[0] += pet_config.acceleration[0]
    v.motion[1] += pet_config.acceleration[1]

    if -v.motion[0] > v.position[0] - left_edge:
        v.motion[0] = (-v.motion[0]) * (pet_config.elasticity["left"] / 100)
        v.position[0] = left_edge
    elif v.motion[0] > right_edge - (v.position[0] + pet_config.pet_size[0]):
        v.motion[0] = (-v.motion[0]) * (pet_config.elasticity["right"] / 100)
        v.position[0] = right_edge - pet_config.pet_size[0]
    elif -v.motion[1] > v.position[1] - top_edge:
        v.motion[1] = (-v.motion[1]) * (pet_config.elasticity["top"] / 100)
        v.position[1] = top_edge
    elif v.motion[1] > bottom_edge - (v.position[1] + pet_config.pet_size[1]):
        v.motion[1] = (-v.motion[1]) * (pet_config.elasticity["bottom"] / 100)
        v.position[1] = bottom_edge - pet_config.pet_size[1]

    if v.position[0] == left_edge:
        if abs(v.motion[1]) < pet_config.friction["left"]:
            v.motion[1] = 0
        else:
            v.motion[1] += pet_config.friction["left"] * ((-1) ** (v.motion[1] > 0))
    elif v.position[0] == right_edge - pet_config.pet_size[0]:
        if abs(v.motion[1]) < pet_config.friction["right"]:
            v.motion[1] = 0
        else:
            v.motion[1] += pet_config.friction["right"] * ((-1) ** (v.motion[1] > 0))
    if v.position[1] == top_edge:
        if abs(v.motion[0]) < pet_config.friction["top"]:
            v.motion[0] = 0
        else:
            v.motion[0] += pet_config.friction["top"] * ((-1) ** (v.motion[0] > 0))
    elif v.position[1] == bottom_edge - pet_config.pet_size[1]:
        if abs(v.motion[0]) < pet_config.friction["bottom"]:
            v.motion[0] = 0
        else:
            v.motion[0] += pet_config.friction["bottom"] * ((-1) ** (v.motion[0] > 0))

    v.motion = [round(num, 3) for num in v.motion]
    v.position[0] += v.motion[0]
    v.position[1] += v.motion[1]

    if not all(
        abs(value) != float("inf") for value in list(v.position) + list(v.motion)
    ):
        logger.error(
            state.translater.text(
                "log.physics.invalid",
                "Invalid physics value: position {position}, motion {motion}, reset",
                position=v.position,
                motion=v.motion,
            )
        )
        v.position = [0, 0]
        v.motion = [0, 0]
