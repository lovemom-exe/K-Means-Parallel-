import pytest
from pathlib import Path


def test_real_chart_input():
    from phase_k_plots import series
    root=Path('build-k89/full/000')
    if not (root/'done.json').exists():pytest.skip('requires measured cells')
    y=series(root)
    assert len(y)==5 and min(y)>0
    with pytest.raises(FileNotFoundError):series(Path('build-k89/no-cell'))
