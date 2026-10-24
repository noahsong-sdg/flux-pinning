"""Execute the actual teaching code, including its analytic consistency checks."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pytest


@pytest.mark.parametrize('directory', ['.', 'lessons'])
def test_lesson_executes_from_supported_directories(monkeypatch, directory):
    root = Path(__file__).resolve().parents[1]
    notebook = json.loads((root / 'lessons/01-kramer-scaling.ipynb').read_text())
    monkeypatch.chdir(root / directory)
    monkeypatch.setattr(plt, 'show', lambda: plt.close('all'))
    namespace = {}
    with plt.rc_context():
        for index, cell in enumerate(notebook['cells']):
            if cell['cell_type'] == 'code':
                exec(compile(''.join(cell['source']), f'lesson-cell-{index}', 'exec'), namespace)
    assert namespace['b_peak'] == pytest.approx(.2)
    assert namespace['inferred_Bc2'] == pytest.approx(10.)
    assert namespace['bracket']['lower'] == pytest.approx(35.28109581375443)
