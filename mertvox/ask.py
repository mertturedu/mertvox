"""Input for the studio: a line with history, a menu of commands while you type and a status below it; and lists to choose from with the arrow keys."""
import contextlib
import shutil
import time

from prompt_toolkit import Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.filters import Condition
from prompt_toolkit.history import FileHistory, InMemoryHistory
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import ConditionalContainer, Dimension, HSplit, Layout, VSplit, Window
from prompt_toolkit.layout.controls import BufferControl, FormattedTextControl
from prompt_toolkit.layout.processors import AfterInput, ConditionalProcessor
from prompt_toolkit.styles import Style

from .screen import columns, fit

LOOK = Style.from_dict({"line": "#8787af", "mark": "#af87ff bold", "quiet": "#808080", "chosen": "#af87ff bold", "title": "bold", "warn": "#d7af5f"})
ROWS = 8  # of a menu that are shown at once


def line():
    return [("class:line", "─" * columns())]


def visible(chosen, count, rows):
    """The part of a long list to show, so that the chosen row is in it."""
    first = min(max(0, chosen - rows // 2), max(0, count - rows))
    return range(first, min(count, first + rows))


class Line:
    """The place where you write. `options(text)` returns the menu for what is typed so far: (text to put in, name, explanation)."""

    def __init__(self, history=None, options=lambda text: [], status=lambda: "", hint=lambda: "", terminal=None):
        """terminal: options for the prompt_toolkit Application, used by the tests."""
        self.options, self.status, self.hint = options, status, hint
        self.chosen, self.closed, self.leaving = 0, False, 0.0
        past = InMemoryHistory()
        if history:
            with contextlib.suppress(OSError):
                history.parent.mkdir(parents=True, exist_ok=True)
                past = FileHistory(str(history))
        self.buffer = Buffer(multiline=True, history=past, on_text_changed=self._changed)
        self.terminal = terminal or {}

    def _changed(self, _):
        self.chosen, self.closed = 0, False

    def menu(self):
        text = self.buffer.text
        return [] if self.closed or not text.startswith("/") or "\n" in text else self.options(text)

    def _keys(self):
        keys = KeyBindings()
        open_menu = Condition(lambda: bool(self.menu()))

        @keys.add("enter")
        def accept(event):
            rows, text = self.menu(), self.buffer.text
            if rows and (self.chosen or text.strip() not in [row[0].strip() for row in rows]):
                text = rows[self.chosen][0]
                if text.endswith(" "):  # it needs something more
                    self._put(text)
                    return
            self.buffer.text = text
            self.buffer.append_to_history()
            event.app.exit(result=text)

        @keys.add("escape", "enter")
        @keys.add("c-j")
        def new_line(event):
            self.buffer.insert_text("\n")

        @keys.add("tab", filter=open_menu)
        def complete(event):
            self._put(self.menu()[self.chosen][0].rstrip() + " ")

        @keys.add("up", filter=open_menu)
        def up(event):
            self.chosen = (self.chosen - 1) % len(self.menu())

        @keys.add("down", filter=open_menu)
        def down(event):
            self.chosen = (self.chosen + 1) % len(self.menu())

        @keys.add("up", filter=~open_menu)
        def earlier(event):
            self.buffer.auto_up()

        @keys.add("down", filter=~open_menu)
        def later(event):
            self.buffer.auto_down()

        @keys.add("escape", eager=False)
        def close(event):
            if self.menu():
                self.closed = True
            else:
                self.buffer.text = ""

        @keys.add("c-c")
        def clear(event):
            if self.buffer.text:
                self.buffer.text = ""
            elif time.monotonic() - self.leaving < 3:
                event.app.exit(exception=EOFError)
            else:
                self.leaving = time.monotonic()
                event.app.exit(exception=KeyboardInterrupt)  # the studio stops the sound

        @keys.add("c-d", filter=Condition(lambda: not self.buffer.text))
        def leave(event):
            event.app.exit(exception=EOFError)

        return keys

    def _put(self, text):
        self.buffer.text = text
        self.buffer.cursor_position = len(text)

    def _menu_rows(self):
        rows, lines = self.menu(), []
        self.chosen = min(self.chosen, len(rows) - 1)
        names = max([len(row[1]) for row in rows], default=0) + 3
        for number in visible(self.chosen, len(rows), ROWS):
            _, name, about = rows[number]
            style = "class:chosen" if number == self.chosen else "class:quiet"
            lines.append((style, fit(f"  {fit(name, names)}{about}", columns()).rstrip() + "\n"))
        return lines

    def _below(self):
        if time.monotonic() - self.leaving < 3:
            return [("class:warn", "  Press ctrl-c again to leave")]
        left, right = self.status(), "/ commands · ? help "
        space = columns() - len(left) - len(right) - 2
        return [("class:quiet", f"  {left}" + (" " * space + right if space > 1 else ""))]

    def ask(self):
        """Return one text. Raises EOFError to leave, KeyboardInterrupt for ctrl-c on an empty line."""
        self.buffer.reset()
        empty = Condition(lambda: not self.buffer.text)
        rule = Window(FormattedTextControl(line), height=1)
        hint = ConditionalProcessor(AfterInput(lambda: [("class:quiet", self.hint())]), empty)
        write = Window(BufferControl(self.buffer, input_processors=[hint]), wrap_lines=True, dont_extend_height=True, height=Dimension(min=1, max=12),
                       width=lambda: Dimension(min=1, preferred=columns() - 2, max=columns() - 2))
        body = HSplit([
            rule,
            VSplit([Window(FormattedTextControl([("class:mark", "› ")]), width=2, dont_extend_height=True), write]),
            rule,
            ConditionalContainer(Window(FormattedTextControl(self._menu_rows), dont_extend_height=True), Condition(lambda: bool(self.menu()))),
            ConditionalContainer(Window(FormattedTextControl(self._below), height=1), ~Condition(lambda: bool(self.menu()))),
        ])
        app = Application(Layout(body, focused_element=write), key_bindings=self._keys(), style=LOOK, erase_when_done=True, refresh_interval=0.5,
                          enable_page_navigation_bindings=False, **self.terminal)
        app.ttimeoutlen, app.timeoutlen = 0.05, 0.15  # the escape key alone answers at once
        return app.run()


def pick(title, rows, chosen=0, hear=None, note="", terminal=None):
    """A list to choose from with the arrow keys. rows: texts. Returns the number of the row, or None. hear(number) is called by the space key."""
    state = {"at": max(0, chosen)}
    keys = KeyBindings()

    def move(by):
        state["at"] = (state["at"] + by) % len(rows)

    keys.add("up")(lambda event: move(-1))
    keys.add("down")(lambda event: move(1))
    keys.add("pageup")(lambda event: move(-min(5, state["at"])))
    keys.add("pagedown")(lambda event: move(min(5, len(rows) - 1 - state["at"])))
    keys.add("enter")(lambda event: event.app.exit(result=state["at"]))
    for key in ("escape", "q", "c-c", "c-d"):
        keys.add(key)(lambda event: event.app.exit(result=None))
    if hear:
        keys.add("space")(lambda event: hear(state["at"]))

    def draw():
        most = max(4, min(len(rows), 15, shutil.get_terminal_size().lines - 7))
        lines = [("class:title", f"  {title}\n"), ("", "\n")]
        for number in visible(state["at"], len(rows), most):
            here = number == state["at"]
            lines.append(("class:chosen" if here else "", fit(f"  {'❯' if here else ' '} {rows[number]}", columns()).rstrip() + "\n"))
        more = f"{state['at'] + 1} of {len(rows)} · " if len(rows) > most else ""
        keys_line = f"  {more}↑↓ move · enter choose{' · space listen' if hear else ''} · esc cancel"
        return [*lines, ("", "\n"), *[("class:quiet", f"  {note}\n")] * bool(note), ("class:quiet", keys_line)]

    app = Application(Layout(HSplit([Window(FormattedTextControl(line), height=1), Window(FormattedTextControl(draw, show_cursor=False))])),
                      key_bindings=keys, style=LOOK, erase_when_done=True, **(terminal or {}))
    app.ttimeoutlen, app.timeoutlen = 0.05, 0.15
    return app.run()

