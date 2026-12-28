@pyscript_compile
def check_serialisation(entity_state):
    try:
        entity_state.as_dict_json
        return None
    except Exception as err:
        return f"{type(err).__name__}: {err}"


@service
def audit_serialisation():
    entities = hass.states.async_all()
    failures = 0

    log.warning(
        f"SERIALISATION AUDIT: Checking {len(entities)} entities"
    )

    for index, entity_state in enumerate(entities):
        error = check_serialisation(entity_state)

        if error is not None:
            failures += 1

            log.error(
                f"SERIALISATION AUDIT: "
                f"{entity_state.entity_id}: {error}"
            )

        if index % 100 == 0:
            task.sleep(0.01)

    log.warning(
        f"SERIALISATION AUDIT: Complete. "
        f"{failures} failures from {len(entities)} entities"
    )