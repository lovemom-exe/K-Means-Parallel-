def test_reference_is_tie_stable_and_finite():
    from phase_k_repro import final_objective
    import numpy as np
    x=np.array([[0],[1],[2]],dtype=np.uint8)
    labels,sse=final_objective(x, np.array([[0.],[2.]]))
    assert list(labels)==[0,0,1] and sse==1


def test_storage_requires_same_logical_source():
    from phase_k_storage_check import agree
    import pytest
    x=dict(logical='a',labels='b',centers='c',sse=2.0,initial='d')
    agree(x,dict(x,sse=2.0+1e-13))
    for field in ('logical','labels','centers','initial'):
        with pytest.raises(ValueError):agree(x,dict(x,**{field:'changed'}))
