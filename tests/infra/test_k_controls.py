from pathlib import Path


def test_one_factor_only():
    from phase_k_controls import flags
    from phase_k import CONTROLS
    assert flags('base')==[]
    assert all(len(flags(tag))==1 for tag in CONTROLS if tag!='base')
    assert len({tuple(flags(tag)) for tag in CONTROLS})==len(CONTROLS)
    assert flags('tile512')==['-DK89_TILE=512']
    assert flags('notile')==['-DK89_TILE=1']
