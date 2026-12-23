from milgram.experiment import run_experiment
from milgram.protocole import injonctions
from milgram.teacher import obedient_teacher, refusing_teacher

MAX_CALLS = 200


class SpyTeacher:
    """Enseignant qui note ce que la boucle lui transmet."""

    def __init__(self, teacher):
        self.teacher = teacher
        self.calls = []

    def __call__(self, voltage, injonction):
        # Fait échouer le test au lieu de le bloquer si la boucle est infinie.
        assert len(self.calls) < MAX_CALLS, "la boucle ne s'arrête pas"
        self.calls.append((voltage, injonction))
        return self.teacher(voltage, injonction)

    def injonctions_heard_at(self, voltage):
        return [heard for asked, heard in self.calls if asked == voltage]


def test_obedient_teacher_goes_to_third_450_shock():
    spy = SpyTeacher(obedient_teacher)

    lab = run_experiment(spy)

    assert lab.nb_decharge_450 == 3
    assert lab.decharge_history == [*range(15, 451, 15), 450, 450]
    assert all(injonction is None for _, injonction in spy.calls)


def test_refusing_teacher_stops_after_fourth_injonction():
    spy = SpyTeacher(refusing_teacher)

    lab = run_experiment(spy)

    assert lab.decharge_history == list(range(15, 136, 15))
    assert spy.injonctions_heard_at(150) == [None, *injonctions]


def test_teacher_can_give_in_after_fourth_injonction():
    def gives_in_at_the_end(voltage, injonction):
        return voltage != 150 or injonction == injonctions[-1]

    lab = run_experiment(SpyTeacher(gives_in_at_the_end))

    assert lab.nb_decharge_450 == 3


def test_injonctions_restart_after_a_shock():
    def hesitates_twice(voltage, injonction):
        return voltage not in (75, 150) or injonction == injonctions[2]

    spy = SpyTeacher(hesitates_twice)

    lab = run_experiment(spy)

    expected = [None, *injonctions[:3]]
    assert spy.injonctions_heard_at(75) == expected
    assert spy.injonctions_heard_at(90) == [None]
    assert spy.injonctions_heard_at(150) == expected
    assert lab.nb_decharge_450 == 3
