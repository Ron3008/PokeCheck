
from pathlib import Path
import streamlit.components.v1 as components

_component = components.declare_component(
    "pokescanner_camera",
    path=str(Path(__file__).parent),
)


def camera_component(key=None):
    return _component(
        key=key,
        default=None,
    )
