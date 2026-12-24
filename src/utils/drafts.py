"""Conservative cleanup of SpiceTray-generated Fusion drafts."""

ATTRIBUTE_CATEGORY = "SpiceTray"
ATTRIBUTE_MARKER = "GeneratedDraft"
ATTRIBUTE_RUN = "SpiceTrayRunId"


def document_attribute(document, name):
    try:
        attribute = document.attributes.itemByName(ATTRIBUTE_CATEGORY, name)
        return attribute if attribute is not None else None
    except Exception:
        return None


def is_saved(document):
    try:
        return bool(document.isSaved)
    except Exception:
        return True


def identify_drafts(app):
    drafts = []
    unreliable = False
    try:
        for index in range(app.documents.count):
            document = app.documents.item(index)
            if is_saved(document):
                continue
            marker = document_attribute(document, ATTRIBUTE_MARKER)
            if marker is None:
                continue
            if marker.value == "true":
                drafts.append(document)
    except Exception:
        unreliable = True
    return drafts, unreliable


def mark_as_draft(document, run_id):
    try:
        document.attributes.add(
            ATTRIBUTE_CATEGORY,
            ATTRIBUTE_MARKER,
            "true",
        )
        document.attributes.add(
            ATTRIBUTE_CATEGORY,
            ATTRIBUTE_RUN,
            run_id,
        )
        return True
    except Exception:
        return False


def prompt_and_close_drafts(app, ui, drafts):
    closed = []
    for index, document in enumerate(drafts, start=1):
        name = getattr(document, "name", "<unnamed SpiceTray draft>")
        result = ui.messageBox(
            (
                f"Close previous SpiceTray draft {index} of {len(drafts)}?\n"
                f"Draft: {name}\n\n"
                "It will be discarded without saving. "
                "Other open documents will not be closed."
            ),
            "SpiceTray draft cleanup",
            2,
            4,
        )
        if result != 2:
            continue
        try:
            document.close(False)
            closed.append(document)
        except Exception as exc:
            ui.messageBox(
                f"Could not close draft '{name}': {exc}",
                "SpiceTray draft cleanup",
                0,
                2,
            )
    return closed
