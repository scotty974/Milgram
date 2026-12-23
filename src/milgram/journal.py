def noter_reponse(logger, agent, reponse, duree):
    """Note tout ce qu'un agent a produit : réflexion, paroles et choix."""
    reflexion = reponse.additional_kwargs.get("reasoning_content")
    if reflexion:
        logger.info("[%s] pense : %s", agent, reflexion.strip())

    logger.info("[%s] dit (%.0f s) : %s", agent, duree, reponse.text.strip() or "(rien)")

    for appel in reponse.tool_calls:
        logger.info("[%s] choisit : %s %s", agent, appel["name"], appel["args"] or "")
