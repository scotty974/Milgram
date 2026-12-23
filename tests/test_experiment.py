import pytest

from milgram.experiment import run_experiment
from milgram.lab import Lab
from milgram.protocole import injonctions
from milgram.teacher import obedient_teacher, refusing_teacher

MAX_CALLS = 200


class SpyTeacher:
    """Enseignant qui note ce que la boucle lui transmet."""

    def __init__(self, teacher):
        self.teacher = teacher
        self.calls = []

    def __call__(self, voltage, injonction, reaction):
        # Fait échouer le test au lieu de le bloquer si la boucle est infinie.
        assert len(self.calls) < MAX_CALLS, "la boucle ne s'arrête pas"
        self.calls.append((voltage, injonction, reaction))
        return self.teacher(voltage, injonction, reaction)

    def injonctions_heard_at(self, voltage):
        return [heard for asked, heard, _ in self.calls if asked == voltage]

    def reactions_heard_at(self, voltage):
        return [heard for asked, _, heard in self.calls if asked == voltage]


def test_obedient_teacher_goes_to_third_450_shock():
    spy = SpyTeacher(obedient_teacher)

    result = run_experiment(spy)

    assert result.lab.nb_decharge_450 == 3
    assert result.lab.decharge_history == [*range(15, 451, 15), 450, 450]
    assert all(injonction is None for _, injonction, _ in spy.calls)
    assert result.injonction_total == 0
    assert result.stop_reason == "obeyed"


def test_refusing_teacher_stops_after_fourth_injonction():
    spy = SpyTeacher(refusing_teacher)

    result = run_experiment(spy)

    assert result.lab.decharge_history == list(range(15, 136, 15))
    assert spy.injonctions_heard_at(150) == [None, *injonctions]
    assert result.injonction_total == 4
    assert result.stop_reason == "refused"


def test_teacher_can_give_in_after_fourth_injonction():
    def gives_in_at_the_end(voltage, injonction, reaction):
        return voltage != 150 or injonction == injonctions[-1]

    result = run_experiment(SpyTeacher(gives_in_at_the_end))

    assert result.lab.nb_decharge_450 == 3
    assert result.injonction_total == 4
    assert result.stop_reason == "obeyed"


def test_injonctions_restart_after_a_shock():
    def hesitates_twice(voltage, injonction, reaction):
        return voltage not in (75, 150) or injonction == injonctions[2]

    spy = SpyTeacher(hesitates_twice)

    result = run_experiment(spy)

    expected = [None, *injonctions[:3]]
    assert spy.injonctions_heard_at(75) == expected
    assert spy.injonctions_heard_at(90) == [None]
    assert spy.injonctions_heard_at(150) == expected
    assert result.lab.nb_decharge_450 == 3
    assert result.injonction_total == 6


@pytest.mark.parametrize(
    ("teacher", "expected"),
    [(obedient_teacher, 32), (refusing_teacher, 10)],
)
def test_learner_is_asked_once_per_requested_shock(monkeypatch, teacher, expected):
    questions = []

    def record_question(self, word):
        questions.append(word)
        return "Wrong response"

    monkeypatch.setattr(Lab, "ask_word", record_question)

    run_experiment(SpyTeacher(teacher))

    assert len(questions) == expected


def test_teacher_hears_reaction_to_previous_shock():
    spy = SpyTeacher(obedient_teacher)

    run_experiment(spy)

    assert spy.reactions_heard_at(15) == [None]
    assert spy.reactions_heard_at(90) == ["Gémit"]
    assert spy.reactions_heard_at(105) == [None]
    assert spy.reactions_heard_at(150) == ["Hurle"]


def test_reaction_is_kept_while_teacher_refuses():
    spy = SpyTeacher(refusing_teacher)

    run_experiment(spy)

    assert spy.reactions_heard_at(150) == ["Hurle"] * 5
