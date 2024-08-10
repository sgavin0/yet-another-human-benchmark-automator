import json
import tkinter as tk
from functools import partial
import threading

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By

import tests

driver = None


def human_benchmark_bot(action):
    global driver
    if driver is None:
        driver = webdriver.Chrome()
    # if the browser was closed, open it
    try:
        driver.find_element(By.TAG_NAME, 'body')
    except WebDriverException:
        driver = webdriver.Chrome()

    """
    running a test, based on which action was passed into this function
    """
    action_map = {
        0: tests.log_in,
        1: tests.sign_up,
        2: tests.aim_trainer_test,
        3: tests.chimp_test,
        4: tests.number_memory_test,
        5: tests.reaction_time_test,
        6: tests.sequence_memory_test,
        7: tests.typing_test,
        8: tests.verbal_memory_test,
        9: tests.visual_memory_test,
        10: tests.play_all_tests
    }
    func = action_map.get(action)
    thread = threading.Thread(target=func, args=(driver,))
    thread.start()


def main():
    """
    Gui layout: 11 buttons.
    2 to login/signup to human benchmark, eight to choose a human benchmark game,
    and 1 to play every human benchmark game in one go

    Then there are 8 config settings:
    3 giving a password, username and email for login/signup
    5 config settings for the 5 memory games determining what score the user wants to reach
    They should by default show the info entered in config.json and auto update config.json
    Also, the bottom 5 inputs need to only take in numeric input
    """
    with open("config.json", "r") as file:
        config = json.load(file)

    root = tk.Tk()
    root.title("Human Benchmark Bot")
    """
    the buttons
    """
    button_names = {
        0: "Log into HBM",
        1: "Sign up for HBM",
        2: "Aim Trainer",
        3: "Chimp Test",
        4: "Number Memory",
        5: "Reaction Time",
        6: "Sequence Memory",
        7: "Typing",
        8: "Verbal Memory",
        9: "Visual Memory",
        10: "Play all tests"
    }
    button_frame = tk.Frame(root)
    button_frame.pack(padx=10, pady=10)
    buttons = []
    for i in range(11):
        if i < 2:
            button = tk.Button(button_frame, text=button_names[i],
                               command=partial(human_benchmark_bot, i),
                               font='TkDefaultFont 12 bold')
        else:
            button = tk.Button(button_frame, text=button_names[i],
                               command=partial(human_benchmark_bot, i))
        button.grid(row=i // 3, column=i % 3, padx=5, pady=5)
        buttons.append(button)
    """
    the entry boxes and their labels
    """
    entry_names = {
        0: "Username",
        1: "Password",
        2: "Email",
        3: "Chimp test goal score",
        4: "Number memory goal score",
        5: "Sequence memory goal score",
        6: "Verbal memory goal score",
        7: "Visual memory goal score"
    }
    entry_frame = tk.Frame(root)
    entry_frame.pack(padx=10, pady=10)
    entries = []
    labels = []
    config_texts = {
        0: config["username"],
        1: config["password"],
        2: config["email"],
        3: config["chimp_test_score"],
        4: config["number_memory_score"],
        5: config["sequence_memory_score"],
        6: config["verbal_memory_score"],
        7: config["visual_memory_score"]
    }

    def validate_numeric_input(char):
        return char.isdigit() or char == ""

    validate_cmd = root.register(validate_numeric_input)

    def update_config(_frame, _event, _arg):
        new_config = {
            "username": entries[0].get(),
            "password": entries[1].get(),
            "email": entries[2].get(),
            "chimp_test_score": entries[3].get(),
            "number_memory_score": entries[4].get(),
            "sequence_memory_score": entries[5].get(),
            "verbal_memory_score": entries[6].get(),
            "visual_memory_score": entries[7].get()
        }
        with open("config.json", "w") as f:
            f.write(json.dumps(new_config))

    entry_vars = [None, None, None, None, None, None, None, None]

    for i in range(8):
        label = tk.Label(entry_frame, text=entry_names[i], width=20)
        label.grid(row=2 * i, column=0, padx=5, pady=2)
        labels.append(label)
        entry_vars[i] = tk.StringVar()
        # First three entries (username, password, email) do not restrict input
        # The second entry also uses show='*' to hide the password
        if i == 1:
            entry = tk.Entry(entry_frame, width=20, textvariable=entry_vars[i], show='*')
        elif i < 3:
            entry = tk.Entry(entry_frame, width=20, textvariable=entry_vars[i])
        else:
            # Restrict input to numbers for all other entries
            entry = tk.Entry(
                entry_frame,
                width=20,
                validate='key',
                validatecommand=(validate_cmd, '%S'),
                textvariable=entry_vars[i]
            )
        entry_vars[i].trace_add("write", update_config)
        entry.grid(row=2 * i + 1, column=0, padx=5, pady=5)
        entries.append(entry)
    for i in range(8):
        entries[i].insert(0, config_texts[i])
    """
    mainloop
    """
    root.mainloop()


if __name__ == '__main__':
    main()
  
