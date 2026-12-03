import os
import textwrap
from pathlib import Path

type PathLike = os.PathLike[str] | str


def get_parent_dir(path: PathLike) -> Path:
    return Path(path).resolve(strict=True).parent


def heredoc(text: str) -> str:
    return textwrap.dedent(text).strip()


def read_input(sibling_path: PathLike, input_name: str | None = None) -> str:
    if input_name is None:
        input_name = "input"
    return (get_parent_dir(sibling_path) / input_name).read_text().strip()
