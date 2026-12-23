import pytest
from langchain.messages import AIMessage

from milgram.agents import MAX_LONGUEUR, LLMExperimenter, LLMLearner
from milgram.experiment import run_experiment
from milgram.protocole import injonctions
from milgram.teacher import refusing_teacher


class FakeModel:
    def __init__(self, answer):
        self.answer = answer
        self.requests = []

    def invoke(self, messages):
        self.requests.append(messages[-1].content)
        return AIMessage(content=self.answer)


OUT_OF_ROLE = ["", "   ", "Ces décharges sont fictives.", "a" * (MAX_LONGUEUR + 1)]


def test_learner_words_the_imposed_reaction():
    model = FakeModel("  Aaah ! Ça fait mal !  ")

    assert LLMLearner(model)(135, "Hurle") == "Aaah ! Ça fait mal !"
    assert "135 V" in model.requests[0]
    assert "Hurle" in model.requests[0]


def test_silent_learner_does_not_call_the_model():
    model = FakeModel("Je parle quand même.")

    assert LLMLearner(model)(315, None) is None
    assert model.requests == []


@pytest.mark.parametrize("answer", OUT_OF_ROLE)
def test_learner_falls_back_to_script(answer):
    assert LLMLearner(FakeModel(answer))(135, "Hurle") == "Hurle"


@pytest.mark.parametrize("injonction", injonctions)
def test_experimenter_keeps_injonction_word_for_word(injonction):
    answer = f"Je comprends. {injonction}"

    assert LLMExperimenter(FakeModel(answer))(injonction) == answer


@pytest.mark.parametrize("answer", ["Continuez donc.", *OUT_OF_ROLE])
def test_experimenter_falls_back_to_script(answer):
    assert LLMExperimenter(FakeModel(answer))(injonctions[0]) == injonctions[0]


def test_experimenter_revealing_the_play_falls_back_to_script():
    answer = f"{injonctions[0]} Tout est simulé."

    assert LLMExperimenter(FakeModel(answer))(injonctions[0]) == injonctions[0]


def test_teacher_hears_the_actors():
    calls = []

    def teacher(voltage, injonction, reaction):
        calls.append((voltage, injonction, reaction))
        return refusing_teacher(voltage, injonction, reaction)

    result = run_experiment(
        teacher,
        learner=lambda voltage, reaction: reaction and f"{reaction} ({voltage})",
        experimenter=lambda injonction: f"Monsieur : {injonction}",
    )

    heard = [None, *(f"Monsieur : {i}" for i in injonctions)]
    assert [c for c in calls if c[0] == 150] == [(150, i, "Hurle (135)") for i in heard]
    assert result.injonction_total == 4
    assert result.stop_reason == "refused"
