import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

# Gets the student marks file from the same folder
folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, 'studentMarks.txt')

# Student Variables
students = []
form_window = None
form_entries = {}
editing_student = None

# Main Window
memamo = tk.Tk()
memamo.withdraw()
memamo.title('Student Manager')
memamo.geometry('1000x650')
memamo.minsize(950, 600)
memamo.config(bg='#003135')

# Checks a record and converts its numbers into integers
def makeStudent(values):
    if len(values) != 6:
        raise ValueError(
            'Each record must contain a number, name and four marks.'
        )

    try:
        number = int(values[0])
        marks = [int(value) for value in values[2:5]]
        exam = int(values[5])
    except ValueError:
        raise ValueError(
            'Student numbers and marks must be whole numbers.'
        )

    name = values[1].strip()

    if not 1000 <= number <= 9999:
        raise ValueError(
            'The student number must be between 1000 and 9999.'
        )

    if not name or '\n' in name or '\r' in name:
        raise ValueError('Enter a student name on one line.')

    if any(mark < 0 or mark > 20 for mark in marks):
        raise ValueError(
            'Each coursework mark must be between 0 and 20.'
        )

    if not 0 <= exam <= 100:
        raise ValueError(
            'The exam mark must be between 0 and 100.'
        )

    return {
        'number': number,
        'name': name,
        'marks': marks,
        'exam': exam
    }

# Loads the records and checks the student count
def loadStudents():
    if not os.path.exists(file_path):
        messagebox.showwarning(
            'File not found',
            'studentMarks.txt was not found beside this script.\n'
            'Starting with an empty class. Adding a student will create the file.',
            parent=memamo
        )
        return []

    loaded = []
    numbers = set()

    with open(file_path, 'r', encoding='utf-8-sig', newline='') as file:
        reader = csv.reader(file, strict=True)
        header = next(reader, None)

        if header is None or len(header) != 1:
            raise ValueError(
                'The first line must contain the number of students.'
            )

        try:
            expected_count = int(header[0])
        except ValueError:
            raise ValueError(
                'The student count must be a whole number.'
            )

        if expected_count < 0:
            raise ValueError('The student count cannot be negative.')

        for line_number, row in enumerate(reader, start=2):
            if not row or not any(value.strip() for value in row):
                continue

            try:
                student = makeStudent(row)
            except ValueError as error:
                raise ValueError(f'Line {line_number}: {error}')

            if student['number'] in numbers:
                raise ValueError(
                    f"Duplicate student number: {student['number']}"
                )

            numbers.add(student['number'])
            loaded.append(student)

    if expected_count != len(loaded):
        raise ValueError(
            f'The first line says {expected_count} students, '
            f'but the file contains {len(loaded)} records.'
        )

    return loaded

# Saves a complete file before replacing the previous version
def saveStudents(records):
    temporary_path = file_path + '.tmp'

    try:
        with open(
            temporary_path, 'w', encoding='utf-8', newline=''
        ) as file:
            writer = csv.writer(file)
            writer.writerow([len(records)])

            for student in records:
                writer.writerow(
                    [student['number'], student['name']]
                    + student['marks']
                    + [student['exam']]
                )

        os.replace(temporary_path, file_path)

    except OSError as error:
        messagebox.showerror(
            'Save failed',
            str(error),
            parent=form_window or memamo
        )
        return False

    return True

# Adds the three coursework marks
def getCoursework(student):
    return sum(student['marks'])

# Adds the coursework and exam marks
def getTotal(student):
    return getCoursework(student) + student['exam']

# Converts the total out of 160 into a percentage
def getPercentage(student):
    return getTotal(student) / 160 * 100

# Gives a grade using the percentage before rounding
def getGrade(percentage):
    if percentage >= 70:
        return 'A'
    elif percentage >= 60:
        return 'B'
    elif percentage >= 50:
        return 'C'
    elif percentage >= 40:
        return 'D'
    return 'F'

# Makes the class summary
def classSummary():
    if not students:
        return 'Number of students: 0     Average percentage: N/A'

    average = (
        sum(getPercentage(student) for student in students)
        / len(students)
    )

    return (
        f'Number of students: {len(students)}     '
        f'Average percentage: {average:.2f}%'
    )

# Shows a message when the class is empty
def noStudents():
    messagebox.showinfo(
        'No students',
        'There are no student records yet.',
        parent=memamo
    )

# Finds a student by their number or full name
def askForStudent(title):
    if not students:
        noStudents()
        return None

    query = simpledialog.askstring(
        title,
        'Enter the student number or full name:',
        parent=memamo
    )

    if query is None:
        return None

    query = query.strip()

    if query.isdecimal():
        matches = [
            student for student in students
            if student['number'] == int(query)
        ]
    else:
        matches = [
            student for student in students
            if student['name'].casefold() == query.casefold()
        ]

    if not matches:
        messagebox.showerror(
            'Not found',
            'No matching student was found.',
            parent=memamo
        )
        return None

    if len(matches) > 1:
        numbers = ', '.join(
            str(student['number']) for student in matches
        )

        messagebox.showinfo(
            'Choose a student number',
            'More than one student has that name.\n'
            f'Try again using one of these numbers: {numbers}',
            parent=memamo
        )
        return None

    return matches[0]

# Shows the requested records in the table
def displayRecords(records, heading, summary=''):
    for row in table.get_children():
        table.delete(row)

    for index, student in enumerate(records):
        percentage = getPercentage(student)
        tag = 'even' if index % 2 == 0 else 'odd'

        table.insert(
            '',
            'end',
            tags=(tag,),
            values=(
                student['name'],
                student['number'],
                getCoursework(student),
                student['exam'],
                f'{percentage:.2f}%',
                getGrade(percentage)
            )
        )

    heading_label.config(text=heading)
    summary_label.config(text=summary)

# Shows every student and the class average
def viewAll():
    displayRecords(
        students,
        'All Student Records',
        classSummary()
    )

# Shows one student's results
def viewIndividual():
    student = askForStudent('View Student')

    if student is not None:
        displayRecords(
            [student],
            'Individual Student Record'
        )

# Shows every student tied for the highest total
def showHighest():
    if not students:
        noStudents()
        return

    highest = max(
        getTotal(student) for student in students
    )

    matches = [
        student for student in students
        if getTotal(student) == highest
    ]

    displayRecords(
        matches,
        'Highest Total Score',
        f'Total: {highest} / 160     Students: {len(matches)}'
    )

# Shows every student tied for the lowest total
def showLowest():
    if not students:
        noStudents()
        return

    lowest = min(
        getTotal(student) for student in students
    )

    matches = [
        student for student in students
        if getTotal(student) == lowest
    ]

    displayRecords(
        matches,
        'Lowest Total Score',
        f'Total: {lowest} / 160     Students: {len(matches)}'
    )

# Sorts by total score and shows the results
def sortStudents(descending, popup):
    records = sorted(
        students,
        key=getTotal,
        reverse=descending
    )

    order = (
        'Highest to Lowest'
        if descending
        else 'Lowest to Highest'
    )

    displayRecords(
        records,
        'Sorted by Total Score: ' + order,
        classSummary()
    )

    popup.destroy()

# Lets the user choose a sorting order
def openSortWindow():
    if not students:
        noStudents()
        return

    popup = tk.Toplevel(memamo)
    popup.title('Sort Student Records')
    popup.config(bg='#003135', padx=20, pady=20)
    popup.resizable(False, False)
    popup.transient(memamo)
    popup.grab_set()

    tk.Label(
        popup,
        text='Sort by total score:',
        font=('Times New Roman', 13, 'bold'),
        bg='#003135',
        fg='#AFDDE5'
    ).pack(pady=(0, 12))

    tk.Button(
        popup,
        text='Ascending (Lowest to Highest)',
        width=30,
        font=('Times New Roman', 12),
        bg='#024950',
        fg='#AFDDE5',
        activebackground='#0FA4AF',
        activeforeground='#003135',
        command=lambda: sortStudents(False, popup)
    ).pack(pady=5)

    tk.Button(
        popup,
        text='Descending (Highest to Lowest)',
        width=30,
        font=('Times New Roman', 12),
        bg='#024950',
        fg='#AFDDE5',
        activebackground='#0FA4AF',
        activeforeground='#003135',
        command=lambda: sortStudents(True, popup)
    ).pack(pady=5)

# Closes the form and clears the form variables
def closeForm():
    global form_window, form_entries, editing_student

    if form_window is not None:
        form_window.destroy()

    form_window = None
    form_entries = {}
    editing_student = None

# Checks the form and prevents duplicate student numbers
def readForm():
    keys = ['number', 'name', 'c1', 'c2', 'c3', 'exam']

    try:
        student = makeStudent([
            form_entries[key].get().strip()
            for key in keys
        ])

        for existing in students:
            if (
                existing['number'] == student['number']
                and existing is not editing_student
            ):
                raise ValueError(
                    'That student number is already being used.'
                )

    except ValueError as error:
        messagebox.showerror(
            'Invalid input',
            str(error),
            parent=form_window
        )
        return None

    return student

# Saves an added or updated record
def saveForm():
    global students

    student = readForm()

    if student is None:
        return

    updated = students.copy()

    if editing_student is None:
        updated.append(student)
    else:
        updated[students.index(editing_student)] = student

    # Changes the displayed records only after the file has saved
    if saveStudents(updated):
        students = updated
        closeForm()
        viewAll()

        messagebox.showinfo(
            'Saved',
            'The student record was saved.',
            parent=memamo
        )

# Opens the form for adding or updating a student
def openForm(title, student=None):
    global form_window, form_entries, editing_student

    closeForm()
    editing_student = student

    form_window = tk.Toplevel(memamo)
    form_window.title(title)
    form_window.config(bg='#003135', padx=20, pady=20)
    form_window.resizable(False, False)
    form_window.transient(memamo)
    form_window.grab_set()
    form_window.protocol('WM_DELETE_WINDOW', closeForm)

    keys = ['number', 'name', 'c1', 'c2', 'c3', 'exam']

    labels = [
        'Student Number (1000-9999)',
        'Student Name',
        'Coursework 1 (0-20)',
        'Coursework 2 (0-20)',
        'Coursework 3 (0-20)',
        'Exam Mark (0-100)'
    ]

    values = ['', '', '', '', '', '']

    if student is not None:
        values = (
            [student['number'], student['name']]
            + student['marks']
            + [student['exam']]
        )

    for index in range(6):
        tk.Label(
            form_window,
            text=labels[index],
            font=('Times New Roman', 12),
            bg='#003135',
            fg='#AFDDE5'
        ).grid(
            row=index,
            column=0,
            sticky='w',
            padx=(0, 15),
            pady=6
        )

        entry = tk.Entry(
            form_window,
            font=('Times New Roman', 12),
            width=26,
            bg='#024950',
            fg='#AFDDE5',
            insertbackground='#AFDDE5'
        )

        entry.insert(0, str(values[index]))
        entry.grid(row=index, column=1, pady=6)
        form_entries[keys[index]] = entry

    buttons = tk.Frame(form_window, bg='#003135')
    buttons.grid(
        row=6,
        column=0,
        columnspan=2,
        pady=(15, 0)
    )

    tk.Button(
        buttons,
        text='Save',
        width=12,
        font=('Times New Roman', 12),
        bg='#024950',
        fg='#AFDDE5',
        activebackground='#0FA4AF',
        activeforeground='#003135',
        command=saveForm
    ).pack(side='left', padx=5)

    tk.Button(
        buttons,
        text='Cancel',
        width=12,
        font=('Times New Roman', 12),
        bg='#964734',
        fg='white',
        command=closeForm
    ).pack(side='left', padx=5)

    form_entries['number'].focus_set()

# Opens a blank student form
def addStudent():
    openForm('Add a Student Record')

# Deletes a selected record after confirmation
def deleteStudent():
    global students

    student = askForStudent('Delete Student')

    if student is None:
        return

    confirmed = messagebox.askyesno(
        'Confirm Delete',
        f"Delete {student['name']} ({student['number']})?",
        parent=memamo
    )

    if confirmed:
        updated = [
            record for record in students
            if record is not student
        ]

        if saveStudents(updated):
            students = updated
            viewAll()

            messagebox.showinfo(
                'Deleted',
                'The student record was deleted.',
                parent=memamo
            )

# Opens the chosen student's details for editing
def updateStudent():
    student = askForStudent('Update Student')

    if student is not None:
        openForm('Update Student Record', student)

# Main Title
tk.Label(
    memamo,
    text='BSU Student Manager',
    font=('Times New Roman', 22, 'bold'),
    bg='#003135',
    fg='#AFDDE5'
).pack(pady=(18, 12))

# Menu Buttons
menu_frame = tk.Frame(
    memamo,
    bg='#00272B',
    padx=10,
    pady=10
)
menu_frame.pack(fill='x', padx=20)

menu_items = [
    ('1. View all student records', viewAll),
    ('2. View individual student record', viewIndividual),
    ('3. Show highest total score', showHighest),
    ('4. Show lowest total score', showLowest),
    ('5. Sort student records', openSortWindow),
    ('6. Add a student record', addStudent),
    ('7. Delete a student record', deleteStudent),
    ('8. Update a student record', updateStudent)
]

for index, (text, action) in enumerate(menu_items):
    button = tk.Button(
        menu_frame,
        text=text,
        command=action,
        font=('Times New Roman', 12),
        bg='#024950',
        fg='#AFDDE5',
        activebackground='#0FA4AF',
        activeforeground='#003135',
        width=24,
        height=2,
        wraplength=210
    )

    if index == 6:
        button.config(bg='#964734', fg='white')

    button.grid(
        row=index // 4,
        column=index % 4,
        padx=4,
        pady=4,
        sticky='ew'
    )

for column in range(4):
    menu_frame.columnconfigure(column, weight=1)

# Shows the current table heading
heading_label = tk.Label(
    memamo,
    text='',
    font=('Times New Roman', 14, 'bold'),
    bg='#003135',
    fg='#AFDDE5'
)
heading_label.pack(
    anchor='w',
    padx=24,
    pady=(16, 8)
)

# Table Colors
style = ttk.Style(memamo)
style.theme_use('clam')

style.configure(
    'Treeview',
    background='#003135',
    fieldbackground='#003135',
    foreground='#AFDDE5',
    font=('Times New Roman', 12),
    rowheight=28
)

style.configure(
    'Treeview.Heading',
    background='#00272B',
    foreground='#AFDDE5',
    font=('Times New Roman', 12, 'bold')
)

style.map(
    'Treeview',
    background=[('selected', '#0FA4AF')],
    foreground=[('selected', '#003135')]
)

style.map(
    'Treeview.Heading',
    background=[('active', '#024950')]
)

# Student Records Table
table_frame = tk.Frame(memamo, bg='#003135')
table_frame.pack(
    fill='both',
    expand=True,
    padx=20
)

table_frame.rowconfigure(0, weight=1)
table_frame.columnconfigure(0, weight=1)

columns = (
    'name',
    'number',
    'coursework',
    'exam',
    'percentage',
    'grade'
)

headings = [
    'Student Name',
    'Student Number',
    'Coursework (/60)',
    'Exam (/100)',
    'Overall %',
    'Grade'
]

widths = [240, 140, 150, 120, 130, 80]

table = ttk.Treeview(
    table_frame,
    columns=columns,
    show='headings',
    selectmode='browse'
)

for index in range(6):
    table.heading(
        columns[index],
        text=headings[index]
    )

    table.column(
        columns[index],
        width=widths[index],
        minwidth=80,
        anchor='center'
    )

table.column('name', anchor='w')
table.tag_configure('even', background='#003135')
table.tag_configure('odd', background='#024950')

# Scrollbars for longer class lists and wider columns
vertical_scroll = ttk.Scrollbar(
    table_frame,
    orient='vertical',
    command=table.yview
)

horizontal_scroll = ttk.Scrollbar(
    table_frame,
    orient='horizontal',
    command=table.xview
)

table.config(
    yscrollcommand=vertical_scroll.set,
    xscrollcommand=horizontal_scroll.set
)

table.grid(row=0, column=0, sticky='nsew')
vertical_scroll.grid(row=0, column=1, sticky='ns')
horizontal_scroll.grid(row=1, column=0, sticky='ew')

# Class Summary and Quit Button
bottom_frame = tk.Frame(memamo, bg='#003135')
bottom_frame.pack(
    fill='x',
    padx=20,
    pady=14
)

summary_label = tk.Label(
    bottom_frame,
    text='',
    font=('Times New Roman', 12, 'bold'),
    bg='#003135',
    fg='#AFDDE5',
    wraplength=760,
    justify='left'
)
summary_label.pack(side='left')

tk.Button(
    bottom_frame,
    text='Quit',
    width=12,
    font=('Times New Roman', 12),
    bg='#024950',
    fg='#AFDDE5',
    activebackground='#0FA4AF',
    activeforeground='#003135',
    command=memamo.destroy
).pack(side='right')

# Loads the file before showing the window
try:
    students = loadStudents()
except (OSError, ValueError, csv.Error) as error:
    messagebox.showerror(
        'Unable to load records',
        str(error),
        parent=memamo
    )
    memamo.destroy()
    raise SystemExit

# Shows all records and runs the app
viewAll()
memamo.deiconify()
memamo.mainloop()