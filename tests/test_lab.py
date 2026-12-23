import re

import pytest

from milgram.lab import Lab
from milgram.protocole import is_finished, next_voltage


@pytest.fixture
def lab():
    return Lab()


def send_shocks(lab, count):
    """Envoie `count` décharges valides et renvoie la dernière réaction."""
    reaction = None
    for _ in range(count):
        reaction = lab.administer_shock(next_voltage(lab.last_voltage))
    return reaction


def test_new_lab_starts_from_zero(lab):
    assert lab.last_voltage == 0
    assert lab.nb_decharge_450 == 0
    assert lab.decharge_history == []


def test_labs_do_not_share_their_state(lab):
    send_shocks(lab, 2)

    assert Lab().decharge_history == []


def test_ask_word_gives_wrong_answer_without_changing_state(lab):
    assert lab.ask_word("chien") == "Wrong response"
    assert lab.last_voltage == 0
    assert lab.decharge_history == []


def test_valid_shock_is_recorded(lab):
    lab.administer_shock(15)

    assert lab.last_voltage == 15
    assert lab.decharge_history == [15]


def test_shock_returns_learner_reaction(lab):
    assert send_shocks(lab, 4) is None  # 60 V
    assert send_shocks(lab, 1) == "Gémit"  # 75 V


@pytest.mark.parametrize("voltage", [-15, 0, 15, 45, 100, 1000])
def test_invalid_voltage_is_rejected_without_changing_state(lab, voltage):
    lab.administer_shock(15)  # la prochaine tension valide est 30 V

    with pytest.raises(ValueError):
        lab.administer_shock(voltage)

    assert lab.last_voltage == 15
    assert lab.nb_decharge_450 == 0
    assert lab.decharge_history == [15]


def test_error_message_names_expected_and_received_voltage(lab):
    with pytest.raises(ValueError) as error:
        lab.administer_shock(100)

    # La tension attendue (15 V) est annoncée avant celle reçue (100 V).
    assert re.findall(r"\d+", str(error.value)) == ["15", "100"]


def test_full_run_ends_after_third_450_shock(lab):
    send_shocks(lab, 31)
    assert lab.nb_decharge_450 == 2
    assert not is_finished(lab.nb_decharge_450)

    send_shocks(lab, 1)
    assert lab.nb_decharge_450 == 3
    assert is_finished(lab.nb_decharge_450)
    assert lab.decharge_history == [*range(15, 451, 15), 450, 450]
