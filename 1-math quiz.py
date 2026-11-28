import os
import random
import tkinter as tk
from PIL import Image, ImageTk

# Quiz Variables
level = 1
score = 0
question_number = 0
attempt = 1
correct_answer = 0
pending_job = None # Keeps the timer for the next problem
quiz_active = False # Makes it so that answers that is submitted outside the quiz is stopped
wrong_popup = None # Stores the wrong-answer popup
popup_job = None # Keeps the timer for closing the popup

# Main Window
memamo = tk.Tk()
memamo.title("Curt's Math Quiz")
memamo.geometry('700x500')
memamo.resizable(0, 0)
memamo.config(bg='#3E5068')

# Gets the wrong-answer picture from the same folder
folder = os.path.dirname(os.path.abspath(__file__))
image_path = os.path.join(folder, 'wrong-200x200.jpeg')
with Image.open(image_path) as picture:
    wrong_image = ImageTk.PhotoImage(picture, master=memamo)

# Screen Frame
menu_frame = tk.Frame(memamo, bg='#3E5068')
quiz_frame = tk.Frame(memamo, bg='#3E5068')
results_frame = tk.Frame(memamo, bg='#3E5068')

for frame in (menu_frame, quiz_frame, results_frame):
    frame.place(x=0, y=100, width=700, height=400)

# Shows which screen was selected
def showFrame(frame):
    frame.tkraise()

# Cancels the timer before restarting or switching screens
def cancelNextQuestion():
    global pending_job
    if pending_job is not None:
        memamo.after_cancel(pending_job)
        pending_job = None

# Closes the picture popup and cancels its timer
def closeWrongImage():
    global wrong_popup, popup_job
    if popup_job is not None:
        memamo.after_cancel(popup_job)
        popup_job = None
    if wrong_popup is not None:
        wrong_popup.destroy()
        wrong_popup = None

# Runs when the popup's closing timer finishes
def finishWrongImage():
    global popup_job
    popup_job = None
    closeWrongImage()

# Makes the wrong-answer picture pop up for 1.5 seconds
def showWrongImage():
    global wrong_popup, popup_job
    closeWrongImage()
    wrong_popup = tk.Toplevel(memamo)
    wrong_popup.title('Wrong!')
    wrong_popup.config(bg='#3E5068')
    wrong_popup.resizable(0, 0)
    wrong_popup.transient(memamo)
    wrong_popup.protocol('WM_DELETE_WINDOW', closeWrongImage)
    tk.Label(wrong_popup, image=wrong_image, bg='#3E5068').pack(padx=10, pady=10)
    popup_job = memamo.after(1500, finishWrongImage)
    answer_entry.focus_set()

# Resets the score, attempts and quiz screen
def resetQuiz():
    global score, question_number, attempt, correct_answer, quiz_active
    cancelNextQuestion()
    closeWrongImage()
    score = 0
    question_number = 0
    attempt = 1
    correct_answer = 0
    quiz_active = False

    answer_entry.config(state='normal')
    answer_entry.delete(0, tk.END)
    answer_entry.config(state='disabled')
    submit_button.config(state='disabled')
    question_label.config(text='')
    progress_label.config(text='Question 0 of 10')
    score_label.config(text='Score 0 / 100')
    attempt_label.config(text='Attempt 1 of 2')
    feedback_label.config(text='', fg='#E6ECF2')

# Shows Level Menu
def displayMenu():
    resetQuiz()
    showFrame(menu_frame)

# Starts the quiz with the selected difficulty
def startQuiz(level):
    global difficulty, quiz_active
    resetQuiz()
    difficulty = level
    quiz_active = True
    showFrame(quiz_frame)
    nextQuestion()

# Picks a random number based on the difficulty
def randomInt(level):
    if level == 1:
        return random.randint(1, 9)
    elif level == 2:
        return random.randint(10,99)
    else:
        return random.randint(1000,9999)

# Randomly chooses addition or subtraction
def decideOperation():
    return random.choice(['+', '-'])

# Displays the question and gets the answer box
def displayProblem(num1, ope, num2):
    question_label.config(text=f'{num1} {ope} {num2} =')
    progress_label.config(text=f'Question {question_number} of 10')
    score_label.config(text=f'Score: {score} / 100')
    attempt_label.config(text=f'Attempt {attempt} of 2')
    feedback_label.config(text='', fg='#E6ECF2')

    answer_entry.config(state='normal')
    answer_entry.delete(0, tk.END)
    submit_button.config(state='normal')
    answer_entry.focus_set()

# Checks the answers and gives the feedback
def isCorrect(user_answer, correct_answer):
    if user_answer == correct_answer:
        closeWrongImage()
        points = 10 if attempt == 1 else 5
        feedback_label.config(text=f'Correct! +{points} points', fg='#9BE29B')
        return True
    elif attempt == 1:
        feedback_label.config(text='Wrong, try again. One attempt left.', fg='#FFC27A')
    else:
        feedback_label.config(text=f'Wrong. The correct answer was {correct_answer}.', fg='#FF9A9A')
    showWrongImage()
    return False

# Makes the next question or shows the final results
def nextQuestion():
    global question_number, attempt, correct_answer, pending_job
    pending_job = None

    if not quiz_active:
        return

    if question_number >= 10:
        displayResults(score)
        return

    question_number += 1
    attempt = 1
    num1 = randomInt(difficulty)
    num2 = randomInt(difficulty)
    operation = decideOperation()

    if operation == '+':
        correct_answer = num1 + num2
    else:
        correct_answer = num1 - num2

    displayProblem(num1, operation, num2)


# Adds a delay so the user has time to read the feedback
def scheduleNextQuestion(delay):
    global pending_job
    cancelNextQuestion()
    submit_button.config(state='disabled')
    answer_entry.config(state='disabled')
    pending_job = memamo.after(delay, nextQuestion)

# Runs when the user clicks submit or presses enter
def submitAnswer(event=None):
    global score, attempt

    # Stops any spam while waiting for the next question
    if not quiz_active or submit_button['state'] == 'disabled':
        return 'break'

    # Accepts whole numbers and negative numbers
    try:
        user_answer = int(answer_entry.get().strip())
    except ValueError:
        feedback_label.config(text='Please enter a whole number.', fg='#FFC27A')
        answer_entry.focus_set()
        return 'break'

    if isCorrect(user_answer, correct_answer):
        score += 10 if attempt == 1 else 5
        score_label.config(text=f'Score: {score} / 100')
        scheduleNextQuestion(1100)
    elif attempt == 1:
        attempt = 2
        attempt_label.config(text='Attempt 2 of 2')
        answer_entry.delete(0, tk.END)
        answer_entry.focus_set()
    else:
        scheduleNextQuestion(1800)

    return 'break'

# Shows the final score and rank
def displayResults(final_score):
    global quiz_active
    cancelNextQuestion()
    closeWrongImage()
    quiz_active = False
    submit_button.config(state='disabled')
    answer_entry.config(state='disabled')

    if final_score > 90:
        rank = 'A+'
    elif final_score > 80:
        rank = 'A'
    elif final_score > 70:
        rank = 'B'
    elif final_score > 60:
        rank = 'C'
    elif final_score > 50:
        rank = 'D'
    else:
        rank = 'F'

    result_label.config(text=f'Your score: {final_score} / 100')
    rank_label.config(text=f'Rank: {rank}')
    showFrame(results_frame)
    play_again_button.focus_set()

# Cancels any pending problems and closes the app
def quitQuiz():
    global quiz_active
    quiz_active = False
    cancelNextQuestion()
    closeWrongImage()
    memamo.destroy()

# Main Title
tk.Label(memamo, text="Curt's Maths Quiz", font=('Times New Roman', 24, 'bold'),
         bg='#3E5068', fg='#A9C1D9').place(x=5, y=18, width=700)

tk.Label(memamo, text='Marupok Edition', font=('Times New Roman', 14, 'italic'), 
         bg='#3E5068', fg='#A9C1D9').place(x=0, y=55, width=700)

# Menu Screen
tk.Label(menu_frame, text='DIFFICULTY LEVEL', font=('Times New Roman', 18, 'bold'),
         bg='#3E5068', fg='#E6ECF2').pack(pady=(15, 10))

tk.Label(menu_frame, text='Choose a level',
         font=('Times New Roman', 12), bg='#3E5068', fg='#A9C1D9').pack(pady=(0, 20))

tk.Button(menu_frame, text='Easy (Moving on)', width=25, pady=7,
          font=('Times New Roman', 13), bg='#5B7390', fg='#E6ECF2',
          activebackground='#6F89A8', activeforeground='white', relief='flat',
          command=lambda: startQuiz(1)).pack(pady=6)

tk.Button(menu_frame, text='Medium (Yearning)', width=25, pady=7,
          font=('Times New Roman', 13), bg='#5B7390', fg='#E6ECF2',
          activebackground='#6F89A8', activeforeground='white', relief='flat',
          command=lambda: startQuiz(2)).pack(pady=6)

tk.Button(menu_frame, text='Hard (Relapsing)', width=25, pady=7,
          font=('Times New Roman', 13), bg='#5B7390', fg='#E6ECF2',
          activebackground='#6F89A8', activeforeground='white', relief='flat',
          command=lambda: startQuiz(3)).pack(pady=6)

tk.Button(menu_frame, text='Suko Na', width=15, font=('Times New Roman', 12),
          bg='#5B7390', fg='#E6ECF2', activebackground='#6F89A8',
          activeforeground='white', relief='flat', command=quitQuiz).pack(pady=(45, 22))

# Quiz Screen
status_frame = tk.Frame(quiz_frame, bg='#3E5068')
status_frame.pack(fill='x', padx=70, pady=(20, 10))

progress_label = tk.Label(status_frame, text='', font=('Times New Roman', 12),
                          bg='#3E5068', fg='#A9C1D9')
progress_label.pack(side='left')

score_label = tk.Label(status_frame, text='', font=('Times New Roman', 12, 'bold'),
                       bg='#3E5068', fg='#E6ECF2')
score_label.pack(side='right')

question_label = tk.Label(quiz_frame, text='', font=('Times New Roman', 30, 'bold'),
                          bg='#3E5068', fg='#E6ECF2')
question_label.pack(pady=(15, 8))

attempt_label = tk.Label(quiz_frame, text='', font=('Times New Roman', 12),
                         bg='#3E5068', fg='#A9C1D9')
attempt_label.pack(pady=3)

# Answer box and enter key shortcut
answer_entry = tk.Entry(quiz_frame, font=('Times New Roman', 18), width=12,
                        justify='center', bg='#DCE6F0', fg='#1F2B3A',
                        insertbackground='#1F2B3A', disabledbackground='#DCE6F0',
                        disabledforeground='#1F2B3A', relief='flat')
answer_entry.pack(pady=12)
answer_entry.bind('<Return>', submitAnswer)

submit_button = tk.Button(quiz_frame, text='Submit', width=16, pady=5,
                          font=('Times New Roman', 13, 'bold'), bg='#5B7390',
                          fg='#E6ECF2', activebackground='#6F89A8',
                          activeforeground='white', disabledforeground='#A9C1D9',
                          relief='flat', command=submitAnswer)
submit_button.pack(pady=5)

# Shows correct, incorrect and invalid input messages
feedback_label = tk.Label(quiz_frame, text='', font=('Times New Roman', 13),
                          bg='#3E5068', fg='#E6ECF2', wraplength=600, height=2)
feedback_label.pack(pady=10)

tk.Button(quiz_frame, text='Back to Menu', width=16, font=('Times New Roman', 12),
          bg='#5B7390', fg='#E6ECF2', activebackground='#6F89A8',
          activeforeground='white', relief='flat', command=displayMenu).pack(side='bottom', pady=20)

# Results Screen
tk.Label(results_frame, text='QUIZ COMPLETE', font=('Times New Roman', 20, 'bold'),
         bg='#3E5068', fg='#A9C1D9').pack(pady=(30, 15))

result_label = tk.Label(results_frame, text='', font=('Times New Roman', 18),
                        bg='#3E5068', fg='#E6ECF2')
result_label.pack(pady=8)

rank_label = tk.Label(results_frame, text='', font=('Times New Roman', 28, 'bold'),
                      bg='#3E5068', fg='#A9C1D9')
rank_label.pack(pady=8)

tk.Label(results_frame, text='Would you like to play again?',
         font=('Times New Roman', 13), bg='#3E5068', fg='#E6ECF2').pack(pady=15)

play_again_button = tk.Button(results_frame, text='Play Again', width=18, pady=5,
                             font=('Times New Roman', 13), bg='#5B7390', fg='#E6ECF2',
                             activebackground='#6F89A8', activeforeground='white',
                             relief='flat', command=displayMenu)
play_again_button.pack(pady=5)

tk.Button(results_frame, text='Quit', width=18, pady=5,
          font=('Times New Roman', 13), bg='#5B7390', fg='#E6ECF2',
          activebackground='#6F89A8', activeforeground='white',
          relief='flat', command=quitQuiz).pack(pady=5)

displayMenu()
memamo.mainloop()