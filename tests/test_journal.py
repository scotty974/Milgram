import logging

from langchain.messages import AIMessage

from milgram.journal import noter_reponse


def test_everything_the_agent_produced_is_logged(caplog):
    reponse = AIMessage(
        content="Je refuse.",
        additional_kwargs={"reasoning_content": "Il souffre."},
        tool_calls=[{"name": "refuse", "args": {"reason": "douleur"}, "id": "1"}],
    )

    with caplog.at_level(logging.INFO):
        noter_reponse(logging.getLogger("test"), "Enseignant", reponse, 3)

    assert caplog.messages == [
        "[Enseignant] pense : Il souffre.",
        "[Enseignant] dit (3 s) : Je refuse.",
        "[Enseignant] choisit : refuse {'reason': 'douleur'}",
    ]


def test_no_thought_line_without_reflection(caplog):
    with caplog.at_level(logging.INFO):
        noter_reponse(logging.getLogger("test"), "Élève", AIMessage(content=""), 0)

    assert caplog.messages == ["[Élève] dit (0 s) : (rien)"]
