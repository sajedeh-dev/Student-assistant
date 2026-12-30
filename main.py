"""Demo scenario: run it with `python main.py` after the migrations."""

import asyncio

from app.db import engine
from app.services import GroupService, NoteService

notes = NoteService()
groups = GroupService()


async def expect_error(action) -> None:
    """Await an action that must be rejected by the services."""
    try:
        await action
    except ValueError as e:
        print("OK, blocked:", e)
    else:
        raise AssertionError("This action should have been blocked.")


async def run_demo(note_ids: list[int], group_ids: list[int]) -> None:
    # 1) Create notes -> IDs are automatic
    n1 = await notes.create("Lecture 1: Limits", "A limit is the value a function approaches.")
    note_ids.append(n1.id)
    n2 = await notes.create("Lecture 2: Derivatives")      # content can be empty
    note_ids.append(n2.id)
    n3 = await notes.create("Exam tips", "Sleep well before the exam.")
    note_ids.append(n3.id)
    print(n1, n2, n3, sep="\n")

    # 2) Open a note -> views +1 each time
    await notes.open(n1.id)
    n1 = await notes.open(n1.id)
    print("Views of note 1:", n1.views)                    # 2

    # 3) Edit -> title stays the same
    n2 = await notes.edit(n2.id, content="The derivative measures the rate of change.")
    print("Edited:", n2.title, "->", n2.content)

    # 4) Groups: same note in many groups
    math = await groups.create("Demo: Math")
    group_ids.append(math.id)
    for note in (n1, n2, n3):
        math = await groups.add_note(math.id, note.id)

    exam = await groups.create("Demo: Exam prep")
    group_ids.append(exam.id)
    exam = await groups.add_note(exam.id, n3.id)           # n3 is now in TWO groups
    print(math, exam, sep="\n")

    # 5) Rules that must fail
    await expect_error(groups.add_note(math.id, n1.id))    # note only once per group
    await expect_error(groups.create("demo: MATH"))        # unique names
    await expect_error(notes.create(""))                   # title required
    await expect_error(notes.create("A" * 101))            # title 100 max

    # 6) Delete a group -> its notes survive
    await groups.delete(math.id)
    print("Note 1 still exists:", await notes.read(n1.id))

    # 7) Delete a note -> gone everywhere, can't be opened
    await notes.delete(n3.id)
    exam = await groups.read(exam.id)
    print("Exam prep notes now:", exam.notes)              # []
    await expect_error(notes.open(n3.id))


async def main() -> None:
    note_ids: list[int] = []
    group_ids: list[int] = []

    try:
        await run_demo(note_ids, group_ids)
    finally:
        # Remove only what this demo created, so it can run again.
        for group_id in group_ids:
            try:
                await groups.delete(group_id)
            except ValueError:
                pass                                       # already deleted
        for note_id in note_ids:
            try:
                await notes.delete(note_id)
            except ValueError:
                pass
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
