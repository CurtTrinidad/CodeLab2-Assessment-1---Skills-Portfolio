import os
import random
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

# Gets the folder where this script is saved
folder = os.path.dirname(os.path.abspath(__file__))

# Joke Variables
jokes = []
current_joke = None
image_popup = None       # Stores the picture popup
popup_job = None         # Stores the timer for closing the popup

# Main Window
memamo = tk.Tk()
memamo.withdraw()
memamo.title("Curt's Joke Teller")
memamo.geometry('650x500')
memamo.resizable(False, False)
memamo.config(bg='#2B2B2B')

# Gets the jokes from the text file
def loadJokes():
    joke_path = os.path.join(folder, 'randomJokes.txt')

    # Also accepts the filename used by the uploaded text file
    if not os.path.isfile(joke_path):
        joke_path = os.path.join(folder, 'randomJokes(1).txt')

    loaded_jokes = []
    with open(joke_path, 'r', encoding='utf-8-sig') as file:
        for line in file:
            line = line.strip()

            # Splits the setup and punchline at the first question mark
            if '?' in line:
                setup, punchline = line.split('?', 1)
                setup = setup.strip()
                punchline = punchline.strip()

                if setup and punchline:
                    loaded_jokes.append((setup + '?', punchline))

    if not loaded_jokes:
        raise ValueError('The joke file has no complete jokes to display.')

    return loaded_jokes

# Gets the three pictures and resizes them for the popup
def loadImages():
    images = []
    for name in ['1.jpeg', '2.jpeg', '3.jpeg']:
        image_path = os.path.join(folder, name)

        with Image.open(image_path) as picture:
            picture.thumbnail((200, 200))
            images.append(ImageTk.PhotoImage(picture, master=memamo))

    return images

# Closes the picture popup and cancels its timer
def closeImagePopup():
    global image_popup, popup_job

    if popup_job is not None:
        memamo.after_cancel(popup_job)
        popup_job = None

    if image_popup is not None:
        image_popup.destroy()
        image_popup = None

# Runs when the popup's two-second timer finishes
def finishImagePopup():
    global popup_job
    popup_job = None
    closeImagePopup()

# Makes a random picture pop up for two seconds
def showImagePopup():
    global image_popup, popup_job
    closeImagePopup()

    image_popup = tk.Toplevel(memamo)
    image_popup.title('Surprise!')
    image_popup.config(bg='#2B2B2B')
    image_popup.resizable(False, False)
    image_popup.transient(memamo)
    image_popup.protocol('WM_DELETE_WINDOW', closeImagePopup)

    tk.Label(
        image_popup,
        image=random.choice(joke_images),
        bg='#2B2B2B'
    ).pack(padx=10, pady=10)

    popup_job = memamo.after(2000, finishImagePopup)

# Picks a random joke and clears the previous punchline
def tellJoke():
    global current_joke
    closeImagePopup()

    # Avoids showing the same joke twice in a row
    choices = [joke for joke in jokes if joke != current_joke]
    if not choices:
        choices = jokes

    current_joke = random.choice(choices)
    setup_label.config(text=current_joke[0])
    punchline_label.config(text='')
    punchline_button.config(state='normal')
    next_button.config(state='normal')

# Shows the punchline and a random picture
def showPunchline():
    if current_joke is None:
        return

    punchline_label.config(text=current_joke[1], fg='#FF9696')
    punchline_button.config(state='disabled')
    showImagePopup()

# Closes the popup and the main window
def quitApp():
    closeImagePopup()
    memamo.destroy()

# Loads the jokes and pictures before showing the window
try:
    jokes = loadJokes()
    joke_images = loadImages()
except (OSError, ValueError) as error:
    messagebox.showerror(
        'Unable to load files',
        'Keep the joke file and all three pictures in the same folder '
        f'as this script.\n\n{error}',
        parent=memamo
    )
    memamo.destroy()
    raise SystemExit

# Main Title
title_label = tk.Label(
    memamo, text="Curt's Joke Teller",
    font=('Times New Roman', 22, 'bold'),
    bg='#2B2B2B', fg='#FF9696'
)
title_label.pack(pady=(20, 10))

# Starts a random joke
tell_button = tk.Button(
    memamo, text='Curty tell me a Joke',
    font=('Times New Roman', 13, 'bold'),
    bg='#B23A3A', fg='white',
    activebackground='#C74646', activeforeground='white',
    padx=15, pady=5, command=tellJoke
)
tell_button.pack(pady=5)

# Box for the joke setup
joke_frame = tk.LabelFrame(
    memamo, text='Biru Lang',
    font=('Times New Roman', 12, 'bold'),
    bg='#353535', fg='white', padx=12, pady=8
)
joke_frame.pack(fill='x', padx=30, pady=(15, 10))

setup_label = tk.Label(
    joke_frame, text='Click the button above to hear a joke.',
    font=('Times New Roman', 14),
    bg='#353535', fg='white',
    wraplength=540, height=3
)
setup_label.pack(fill='x')

# Box for the punchline
punchline_frame = tk.LabelFrame(
    memamo, text='Sapakan',
    font=('Times New Roman', 12, 'bold'),
    bg='#353535', fg='#FF9696', padx=12, pady=8
)
punchline_frame.pack(fill='x', padx=30, pady=(0, 15))

punchline_label = tk.Label(
    punchline_frame, text='',
    font=('Times New Roman', 14, 'italic'),
    bg='#353535', fg='#FF9696',
    wraplength=540, height=2
)
punchline_label.pack(fill='x')

# Keeps the three buttons in one row
button_frame = tk.Frame(memamo, bg='#2B2B2B')
button_frame.pack(pady=10)

# Reveals the punchline and shows a picture
punchline_button = tk.Button(
    button_frame, text='Sapakin kita',
    font=('Times New Roman', 12),
    bg='#B23A3A', fg='white',
    activebackground='#C74646', activeforeground='white',
    disabledforeground='#C7A3A3',
    width=15, pady=5, state='disabled',
    command=showPunchline
)
punchline_button.pack(side='left', padx=8)

# Selects another joke
next_button = tk.Button(
    button_frame, text='Next HAHAHA',
    font=('Times New Roman', 12),
    bg='#414141', fg='white',
    activebackground='#555555', activeforeground='white',
    disabledforeground='#9B9B9B',
    width=15, pady=5, state='disabled',
    command=tellJoke
)
next_button.pack(side='left', padx=8)

# Closes the application
quit_button = tk.Button(
    button_frame, text='Suko Nako',
    font=('Times New Roman', 12),
    bg='#414141', fg='#FF9696',
    activebackground='#B23A3A', activeforeground='white',
    width=15, pady=5, command=quitApp
)
quit_button.pack(side='left', padx=8)

# Also closes the popup when the main window's X is clicked
memamo.protocol('WM_DELETE_WINDOW', quitApp)

# Shows the window and runs the app
memamo.deiconify()
memamo.mainloop()