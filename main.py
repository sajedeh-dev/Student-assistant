from app.services import Note, Group


# 1) Create notes -> IDs are automatic (1, 2, 3)
n1 = Note("Lecture 1: Limits", "A limit is the value a function approaches.")
n2 = Note("Lecture 2: Derivatives")            # content can be empty
n3 = Note("Exam tips", "Sleep well before the exam.")
print(n1, n2, n3, sep="\n")

# 2) Open a note -> views +1 each time
n1.open()
n1.open()
print("Views of note 1:", n1.views)            # 2

# 3) Edit
n2.edit(content="The derivative measures the rate of change.")

# 4) Groups: same note in many groups
math = Group("Math")
math.add_note(n1.id)
math.add_note(n2.id)
math.add_note(n3.id)

exam = Group("Exam prep")
exam.add_note(n3.id)                           # n3 is now in TWO groups

# 5) Rules that must fail
for bad_action in (
    lambda: math.add_note(n1.id),              # note only once per group
    lambda: Group("Math"),                     # unique names
    lambda: Note(""),                          # title required
    lambda: Note("A" * 101),                   # title 100 max
):
    try:
        bad_action()
    except ValueError as e:
        print("OK, blocked:", e)

# 6) Delete a group -> its notes survive
math.delete()
print("Note 1 still exists:", Note.get(n1.id))

# 7) Delete a note -> gone everywhere, can't be opened
n3.delete()
print("Exam prep notes now:", exam.notes)      # n3 is skipped
try:
    n3.open()
except LookupError as e:
    print("OK, blocked:", e)