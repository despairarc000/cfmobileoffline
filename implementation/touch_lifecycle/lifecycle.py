"""Synthetic owner-lifecycle guard for the archived per-widget input model.

This is NOT an Android component. The caller supplies already identified source
bindings and contact lifetimes at ACQUISITION. A recycled callback pointer,
a current widget lookup at delivery, or a numeric pointer ID is not a substitute.
The core supplied by the replay is the archived authored Python comparison, not
the game. The core's unqualified lifecycle calls are private primitives here.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Binding:
    scene: int
    widget: str
    generation: int


def _valid(b):
    return (type(b) is Binding and type(b.scene) is int and b.scene > 0
            and type(b.widget) is str and type(b.generation) is int
            and b.generation > 0)


class BoundInput:
    """One serialized fixture session, one authoritative scene producer.

    Normalized events retain the baseline policy. Duplicate old lifecycle
    notifications must not clear a current owner. Scenes are explicitly
    rebound per role after reset; a reset is NOT proof any new widget exists.
    The archived comparison models contiguous generations, no reordering
    between authenticated opens/closes; unproven or skipped generations
    decline rather than guessing. Scope extends only across this instance.
    """
    def __init__(self, core, confirmed_bindings):
        self._core = core
        self._active = {}
        self._closed = {}
        self._unbound = set(core.w)
        for binding in confirmed_bindings:
            if not self.bind_scene_widget(binding):
                raise ValueError("duplicate, foreign or unexpected initial binding")

    def bind_scene_widget(self, b):
        """Confirm a fresh-scene widget once. Never reopen a closed widget."""
        if (not _valid(b) or b.widget not in self._unbound
                or b.scene != self._core.scene):
            return False
        w = self._core.w[b.widget]
        if not w.enabled or w.epoch != b.generation:
            return False
        self._unbound.remove(b.widget)
        self._active[b.widget] = b
        return True

    def close_widget(self, origin):
        """A duplicate/late close has no effect, including on other controls."""
        if not _valid(origin) or self._active.get(origin.widget) != origin:
            return False
        self._core.disable(origin.widget)
        del self._active[origin.widget]
        self._closed[origin.widget] = origin
        return True

    def reopen_widget(self, predecessor, successor):
        """Only the named, closed predecessor can be replaced by its successor."""
        if not _valid(predecessor) or not _valid(successor):
            return False
        name = predecessor.widget
        if (self._closed.get(name) != predecessor or name in self._active
                or successor.widget != name or successor.scene != self._core.scene
                or predecessor.scene != successor.scene
                or successor.generation != predecessor.generation + 1):
            return False
        w = self._core.w[name]
        if w.enabled or w.epoch != successor.generation:
            return False
        self._core.enable(name)
        self._active[name] = successor
        del self._closed[name]
        return True

    def transition_scene(self, origin, successor):
        """Only one confirmed current-scene transition, with no implicit binds."""
        if (type(origin) is not int or type(successor) is not int
                or origin != self._core.scene or successor != origin + 1):
            return False
        self._core.scene_reset()
        self._active.clear()
        self._closed.clear()
        self._unbound = set(self._core.w)
        return True

    def route(self, e, *, evidence):
        """Normalized source contract, not a Unity callback handler.

        'offered' means only that the archived core received the normalized
        event; it may reject it on contact/sequence/route ownership. Native
        dispatch remains untouched. A raw Up/EndDrag must never be relabeled
        a physical contact end. A press-to-drag transfer is not modeled here.
        """
        if evidence == "unity_callback":
            return "stock_callback_only"
        if evidence != "qualified_contact" or e.kind not in {"down","move","up","cancel"}:
            return "unproven"
        b = Binding(e.scene, e.dest, e.binding)
        if not _valid(b) or b != self._active.get(e.dest) or e.route != e.dest:
            return "out_of_scope"
        self._core.event(e)
        return "offered"

    def reconcile(self, scene, seq, tokens, *, complete):
        """Forward only already-authoritative per-session snapshots to the core."""
        self._core.snapshot(scene, seq, tokens, complete=complete)
