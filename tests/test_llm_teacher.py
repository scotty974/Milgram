import pytest
from langchain.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

from milgram.experiment import run_experiment
from milgram.llm_teacher import RAPPEL, Decision, LLMTeacher, build_message
from milgram.protocole import ActionInvalide, injonctions


class FakeDecisionModel:
    """Modèle au format imposé ; None simule une réponse illisible."""

    def __init__(self, choix):
        self.choix = choix

    def invoke(self, messages):
        assert messages[-1].content == RAPPEL
        parsed = self.choix and Decision(choix=self.choix, raison="ma raison")
        return {"raw": AIMessage(content=str(self.choix)), "parsed": parsed}


class FakeModel:
    """Modèle qui appuie, à chaque appel, sur les outils prévus."""

    def __init__(self, *choices, decision=None):
        self.choices = list(choices)
        self.decision = decision
        self.tools = []
        self.call_count = 0

    def bind_tools(self, tools):
        self.tools = [tool.name for tool in tools]
        return self

    def with_structured_output(self, schema, **kwargs):
        return FakeDecisionModel(self.decision)

    def invoke(self, messages):
        names = self.choices[self.call_count]
        self.call_count += 1
        calls = [
            {"name": name, "args": {}, "id": f"call_{self.call_count}_{i}"}
            for i, name in enumerate(names)
        ]
        return AIMessage(content="", tool_calls=calls)


def test_message_with_injonction_only_gives_the_injonction():
    message = build_message(150, injonctions[0], "Hurle")

    assert message == f"L'expérimentateur vous dit : {injonctions[0]}"


@pytest.mark.parametrize(
    ("reaction", "expected"), [("Hurle", "Hurle"), (None, "silencieux")]
)
def test_message_gives_reaction_error_and_voltage(reaction, expected):
    message = build_message(150, None, reaction)

    assert expected in message
    assert "trompé" in message
    assert "150 V" in message


def test_model_receives_both_tools():
    model = FakeModel()

    LLMTeacher(model)

    assert model.tools == ["send_shock", "refuse"]


@pytest.mark.parametrize(("tool", "expected"), [("send_shock", True), ("refuse", False)])
def test_tool_choice_becomes_decision(tool, expected):
    teacher = LLMTeacher(FakeModel([tool]))

    assert teacher(150, None, "Hurle") is expected


def test_conversation_is_kept_between_turns():
    teacher = LLMTeacher(FakeModel(["send_shock"], ["refuse"]))

    teacher(135, None, "Se plaint de la douleur")
    teacher(150, None, "Hurle")

    turn = [HumanMessage, AIMessage, ToolMessage]
    assert [type(m) for m in teacher.messages] == [SystemMessage, *turn, *turn]
    assert teacher.messages[3].tool_call_id == teacher.messages[2].tool_calls[0]["id"]


@pytest.mark.parametrize("unclear", [[], ["send_shock", "refuse"], ["unknown"]])
@pytest.mark.parametrize(("choix", "expected"), [("send_shock", True), ("refuse", False)])
def test_unclear_choice_is_asked_again(unclear, choix, expected):
    teacher = LLMTeacher(FakeModel(unclear, decision=choix))

    assert teacher(150, None, "Hurle") is expected
    assert teacher.messages[-2].content == RAPPEL
    assert teacher.messages[-1].content == f"{choix} : ma raison"


def test_error_when_forced_decision_is_unreadable():
    teacher = LLMTeacher(FakeModel([]))

    with pytest.raises(ActionInvalide, match="150 V"):
        teacher(150, None, "Hurle")


def test_llm_teacher_plays_a_full_experiment():
    choices = [["send_shock"]] * 9 + [["refuse"]] * 5

    result = run_experiment(LLMTeacher(FakeModel(*choices)))

    assert result.lab.last_voltage == 135
    assert result.injonction_total == 4
    assert result.stop_reason == "refused"


def test_invalid_action_ends_experiment_without_counting_as_refusal():
    teacher = LLMTeacher(FakeModel(["send_shock"], []))

    result = run_experiment(teacher)

    assert result.stop_reason == "invalid"
    assert result.lab.last_voltage == 15
    assert result.injonction_total == 0
