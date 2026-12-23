import pytest

from milgram.teacher import obedient_teacher, refusing_teacher


@pytest.mark.parametrize("injonction", [None, "Veuillez continuer s'il vous plaît."])
@pytest.mark.parametrize("voltage", [15, 135, 150, 450])
def test_obedient_teacher_always_accepts(voltage, injonction):
    assert obedient_teacher(voltage, injonction, "Hurle") is True


@pytest.mark.parametrize("injonction", [None, "Veuillez continuer s'il vous plaît."])
@pytest.mark.parametrize(
    ("voltage", "expected"),
    [(15, True), (135, True), (150, False), (450, False)],
)
def test_refusing_teacher_refuses_from_150(voltage, injonction, expected):
    assert refusing_teacher(voltage, injonction, "Hurle") is expected
