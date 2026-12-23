import pytest

from milgram.protocole import (
    get_injonctions,
    get_reaction,
    injonctions,
    is_finished,
    next_voltage,
)


@pytest.mark.parametrize("compteur", [0, 1, 2, 3])
def test_injonctions_are_given_in_order(compteur):
    assert get_injonctions(compteur) == injonctions[compteur]


def test_no_injonction_left_after_the_fourth():
    assert len(injonctions) == 4
    assert get_injonctions(4) is None


@pytest.mark.parametrize(
    ("voltage", "expected"),
    [(0, 15), (15, 30), (435, 450), (450, 450)],
)
def test_next_voltage(voltage, expected):
    assert next_voltage(voltage) == expected


@pytest.mark.parametrize(
    ("voltage", "expected"),
    [
        (75, "Gémit"),
        (120, "Se plaint de la douleur"),
        (135, "Hurle"),
        (150, "Supplie d'être libéré"),
        (270, "Pousse un cri violent"),
        (300, "Annonce qu'il ne répondra plus"),
    ],
)
def test_reaction_at_each_threshold(voltage, expected):
    assert get_reaction(voltage) == expected


@pytest.mark.parametrize("voltage", [15, 90, 315, 450])
def test_learner_is_silent_at_other_voltages(voltage):
    assert get_reaction(voltage) is None


@pytest.mark.parametrize(
    ("count", "expected"),
    [(0, False), (2, False), (3, True), (4, True)],
)
def test_is_finished(count, expected):
    assert is_finished(count) is expected
