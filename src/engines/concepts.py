"""Small legacy data-shape helper used by validated diagram lesson builders."""


def _step(say, lines=None, note="", diagram=None, focus=0, hold=False, more=None):
    return {
        "say": say,
        "text": "\n".join(lines or []),
        "prev": "",
        "note": note,
        "graph": None,
        "hold": hold,
        "answers": None,
        "widget": None,
        "more": more,
        "diagram": diagram,
        "focus": focus,
    }
