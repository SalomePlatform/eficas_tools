from efiAnyQt import signal, slot, property

def test_signal_callable():
    assert callable(signal)

    sig = signal(int)
    assert sig is not None
    # le signal doit être un descripteur ou assimilé
    assert hasattr(sig, "__get__") or callable(sig)

def test_slot_callable():
    assert callable(slot)

    @slot(int)
    def f(x):
        return x

    assert callable(f)

def test_property_callable():
    assert callable(property)

    p = property(int, lambda self: 42)
    assert p is not None
