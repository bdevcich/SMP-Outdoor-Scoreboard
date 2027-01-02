import time
import tkinter as tk
from tkinter import ttk
import scoreboardbackend as sbe
import socket
import pickle


class Scoreboard(tk.Tk):
    # Sleep time for sockets
    SOCKETS_SEND_DELAY_TIME = 0.005
    # Sleep time for horn (length of horn sound)
    HORN_SOUND_TIME = 3

    # LGFEDCBA
    int_to_smp_8_seg = bytearray([
        int("10111111", 2),  # 0 - ABCDEFL
        int("10000110", 2),  # 1 - BCL
        int("11011011", 2),  # 2 - ABDEGL
        int("11001111", 2),  # 3 - ABCDGL
        int("11100110", 2),  # 4 - BCFGL
        int("11101101", 2),  # 5 - ACDFGL
        int("11111101", 2),  # 6 - ACDEFGL
        int("10000111", 2),  # 7 - ABCL
        int("11111111", 2),  # 8 - ABCDEFGL
        int("11101111", 2),  # 9 - ABCDFGL
        int("00000000", 2)   # <None - All Off>
    ])

    # ABCDEFGL
    int_to_smp_8_seg_home_tens = bytearray([
        int("11111101", 2),  # 0 - ABCDEFL
        int("01100001", 2),  # 1 - BCL
        int("11011011", 2),  # 2 - ABDEGL
        int("11110011", 2),  # 3 - ABCDGL
        int("01100111", 2),  # 4 - BCFGL
        int("10110111", 2),  # 5 - ACDFGL
        int("10111111", 2),  # 6 - ACDEFGL
        int("11100001", 2),  # 7 - ABCL
        int("11111111", 2),  # 8 - ABCDEFGL
        int("11110111", 2),  # 9 - ABCDFGL
        int("00000000", 2)   # <None - All Off>
    ])

    int_to_smp_8_seg_main_tens = bytearray([
        int("00000000", 2),  # 0 - All Off When Zero
        int("01100000", 2),  # 1 - BCL
        int("11010000", 2),  # 2 - ABDEGL
        int("01110000", 2),  # 3 - ABCDGL
        int("00000000", 2),  # 4 - Not Possible - All Off
        int("00000000", 2),  # 5 - Not Possible - All Off
        int("00000000", 2),  # 6 - Not Possible - All Off
        int("00000000", 2),  # 7 - Not Possible - All Off
        int("00000000", 2),  # 8 - Not Possible - All Off
        int("00000000", 2),  # 9 - Not Possible - All Off
        int("00000000", 2),  # <None - All Off>
        int("11110000", 2)   # <Not possible - All On>
    ])

    def __init__(self, scoreboard_backend):
        super().__init__()
        self.scoreboard_backend = scoreboard_backend
        self.title("SMP Scoreboard")
        self._job = None

        self.socket_m9_2 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket_m9_2_ip_address = "192.168.7.3"
        self.socket_m9_2_port = 994
        self.socket_m9_2_connected = False
        self.data_m9_2 = bytearray(12)
        self.socket_m12_5 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket_m12_5_ip_address = "192.168.7.3"
        self.socket_m12_5_port = 994
        self.socket_m12_5_connected = False
        self.data_m12_5 = bytearray(12)

        self.home_name_label = tk.Label(self, text="Home", font=("Arial", 14))

        self.main_clock_text = tk.StringVar()
        self.main_clock_text.set(str(self.scoreboard_backend.main_clock // 60) + ":" +
                                 str(self.scoreboard_backend.main_clock % 60).zfill(2))
        self.main_clock = tk.Label(self, textvariable=self.main_clock_text, font=("Arial", 42, "bold"))
        self.main_clock_enabled = False

        self.guest_name_label = tk.Label(self, text="Guest", font=("Arial", 14))

        self.home_score_minus_button = tk.Button(self, text="-",
                                                 command=self.home_score_minus,
                                                 background='lightblue')
        self.home_score_text = tk.StringVar()
        self.home_score_text.set(str(self.scoreboard_backend.home_score))
        self.home_score = tk.Label(self, textvariable=self.home_score_text, font=("Arial", 42, "bold"))
        self.home_score_plus_button = tk.Button(self, text="+",
                                                command=self.home_score_plus,
                                                background='lightblue')

        self.guest_score_minus_button = tk.Button(self, text="-",
                                                  command=self.guest_score_minus,
                                                  background='lightblue')
        self.guest_score_text = tk.StringVar()
        self.guest_score_text.set(str(self.scoreboard_backend.guest_score))
        self.guest_score = tk.Label(self, textvariable=self.guest_score_text, font=("Arial", 42, "bold"))
        self.guest_score_plus_button = tk.Button(self, text="+",
                                                 command=self.guest_score_plus,
                                                 background='lightblue')

        self.period_minus_button = tk.Button(self, text="-",
                                             command=self.period_minus,
                                             background='lightblue')
        self.period_text = tk.StringVar()
        self.period_text.set(str(self.scoreboard_backend.period))
        self.period = tk.Label(self, textvariable=self.period_text, font=("Arial", 42, "bold"))
        self.period_plus_button = tk.Button(self, text="+",
                                            command=self.period_plus,
                                            background='lightblue')

        self.home_penalty_clock_1_text = tk.StringVar()
        if len(self.scoreboard_backend.home_penalty_clocks) > 0:
            self.home_penalty_clock_1_text.set(str(self.scoreboard_backend.home_penalty_clocks[0] // 60) + ":" +
                                               str(self.scoreboard_backend.home_penalty_clocks[0] % 60).zfill(2))
        self.home_penalty_clock_1 = tk.Label(self, textvariable=self.home_penalty_clock_1_text)
        self.home_penalty_clock_1_clear_button = tk.Button(self, text="Clear",
                                                           command=self.home_penalty_clock_1_clear,
                                                           background='lightblue')

        self.home_penalty_clock_2_text = tk.StringVar()
        if len(self.scoreboard_backend.home_penalty_clocks) > 1:
            self.home_penalty_clock_2_text.set(str(self.scoreboard_backend.home_penalty_clocks[1] // 60) + ":" +
                                               str(self.scoreboard_backend.home_penalty_clocks[1] % 60).zfill(2))
        self.home_penalty_clock_2 = tk.Label(self, textvariable=self.home_penalty_clock_2_text)
        self.home_penalty_clock_2_clear_button = tk.Button(self, text="Clear",
                                                           command=self.home_penalty_clock_2_clear,
                                                           background='lightblue')

        self.home_penalty_clock_3_text = tk.StringVar()
        if len(self.scoreboard_backend.home_penalty_clocks) > 2:
            self.home_penalty_clock_3_text.set(str(self.scoreboard_backend.home_penalty_clocks[2] // 60) + ":" +
                                               str(self.scoreboard_backend.home_penalty_clocks[2] % 60).zfill(2))
        self.home_penalty_clock_3 = tk.Label(self, textvariable=self.home_penalty_clock_3_text)
        self.home_penalty_clock_3_clear_button = tk.Button(self, text="Clear",
                                                           command=self.home_penalty_clock_3_clear,
                                                           background='lightblue')

        self.home_penalty_clock_4_text = tk.StringVar()
        if len(self.scoreboard_backend.home_penalty_clocks) > 3:
            self.home_penalty_clock_4_text.set(str(self.scoreboard_backend.home_penalty_clocks[3] // 60) + ":" +
                                               str(self.scoreboard_backend.home_penalty_clocks[3] % 60).zfill(2))
        self.home_penalty_clock_4 = tk.Label(self, textvariable=self.home_penalty_clock_4_text)
        self.home_penalty_clock_4_clear_button = tk.Button(self, text="Clear",
                                                           command=self.home_penalty_clock_4_clear,
                                                           background='lightblue')

        self.guest_penalty_clock_1_text = tk.StringVar()
        if len(self.scoreboard_backend.guest_penalty_clocks) > 0:
            self.guest_penalty_clock_1_text.set(str(self.scoreboard_backend.guest_penalty_clocks[0] // 60) + ":" +
                                                str(self.scoreboard_backend.guest_penalty_clocks[0] % 60).zfill(2))
        self.guest_penalty_clock_1 = tk.Label(self, textvariable=self.guest_penalty_clock_1_text)
        self.guest_penalty_clock_1_clear_button = tk.Button(self, text="Clear",
                                                            command=self.guest_penalty_clock_1_clear,
                                                            background='lightblue')

        self.guest_penalty_clock_2_text = tk.StringVar()
        if len(self.scoreboard_backend.guest_penalty_clocks) > 1:
            self.guest_penalty_clock_2_text.set(str(self.scoreboard_backend.guest_penalty_clocks[1] // 60) + ":" +
                                                str(self.scoreboard_backend.guest_penalty_clocks[1] % 60).zfill(2))
        self.guest_penalty_clock_2 = tk.Label(self, textvariable=self.guest_penalty_clock_2_text)
        self.guest_penalty_clock_2_clear_button = tk.Button(self, text="Clear",
                                                            command=self.guest_penalty_clock_2_clear,
                                                            background='lightblue')

        self.guest_penalty_clock_3_text = tk.StringVar()
        if len(self.scoreboard_backend.guest_penalty_clocks) > 2:
            self.guest_penalty_clock_3_text.set(str(self.scoreboard_backend.guest_penalty_clocks[2] // 60) + ":" +
                                                str(self.scoreboard_backend.guest_penalty_clocks[2] % 60).zfill(2))
        self.guest_penalty_clock_3 = tk.Label(self, textvariable=self.guest_penalty_clock_3_text)
        self.guest_penalty_clock_3_clear_button = tk.Button(self, text="Clear",
                                                            command=self.guest_penalty_clock_3_clear,
                                                            background='lightblue')

        self.guest_penalty_clock_4_text = tk.StringVar()
        if len(self.scoreboard_backend.guest_penalty_clocks) > 3:
            self.guest_penalty_clock_4_text.set(str(self.scoreboard_backend.guest_penalty_clocks[3] // 60) + ":" +
                                                str(self.scoreboard_backend.guest_penalty_clocks[3] % 60).zfill(2))
        self.guest_penalty_clock_4 = tk.Label(self, textvariable=self.guest_penalty_clock_4_text)
        self.guest_penalty_clock_4_clear_button = tk.Button(self, text="Clear",
                                                            command=self.guest_penalty_clock_4_clear,
                                                            background='lightblue')

        self.main_clock_start_button = tk.Button(self, text="Start",
                                                 command=self.main_clock_start,
                                                 background='lightgreen')

        self.scoreboard_messages = tk.Label(self, text='')

        self.horn_button = tk.Button(self, text="Horn", background='lightblue')
        self.horn_button.bind("<ButtonPress>", self.horn_on_press)
        self.horn_button.bind("<ButtonRelease>", self.horn_on_release)
        self.default_bg = self.cget('bg')

        self.main_clock_stop_button = tk.Button(self, text="Stop",
                                                command=self.main_clock_stop,
                                                background='pink')

        self.penalty_clocks_enabled_text = tk.StringVar()
        self.penalty_clocks_enabled_text.set("Disable Penalty Clocks")
        self.penalty_clocks_enabled_button = tk.Button(self, textvariable=self.penalty_clocks_enabled_text,
                                                       command=self.enable_disable_penalty_clocks,
                                                       background='lightblue')

        self.config_separator = ttk.Separator(self, orient="horizontal")

        self.main_clock_warm_up = tk.Label(self, text="Warm Up:")
        temp_text = str(sbe.MAIN_CLOCK_WARM_UP // 60) + ":" + str(sbe.MAIN_CLOCK_WARM_UP % 60).zfill(2)
        self.main_clock_warm_up_time = tk.Label(self, text=temp_text)
        self.main_clock_warm_up_push_button = tk.Button(self, text="Push",
                                                        command=self.main_clock_warm_up_push,
                                                        background='lightblue')
        self.main_clock_period = tk.Label(self, text="Period:")
        temp_text = str(sbe.MAIN_CLOCK_PERIOD // 60) + ":" + str(sbe.MAIN_CLOCK_PERIOD % 60).zfill(2)
        self.main_clock_period_time = tk.Label(self, text=temp_text)
        self.main_clock_period_push_button = tk.Button(self, text="Push",
                                                       command=self.main_clock_period_push,
                                                       background='lightblue')
        self.main_clock_intermission = tk.Label(self, text="Intermission:")
        temp_text = str(sbe.MAIN_CLOCK_INTERMISSION // 60) + ":" + str(sbe.MAIN_CLOCK_INTERMISSION % 60).zfill(2)
        self.main_clock_intermission_time = tk.Label(self, text=temp_text)
        self.main_clock_intermission_push_button = tk.Button(self, text="Push",
                                                             command=self.main_clock_intermission_push,
                                                             background='lightblue')
        self.main_clock_overtime = tk.Label(self, text="Overtime:")
        temp_text = str(sbe.MAIN_CLOCK_OVERTIME // 60) + ":" + str(sbe.MAIN_CLOCK_OVERTIME % 60).zfill(2)
        self.main_clock_overtime_time = tk.Label(self, text=temp_text)
        self.main_clock_overtime_push_button = tk.Button(self, text="Push",
                                                         command=self.main_clock_overtime_push,
                                                         background='lightblue')

        self.main_clock_clear_button = tk.Button(self, text="Clear Main Clock",
                                                 command=self.main_clock_clear,
                                                 background='lightblue')

        self.custom_clock = tk.Label(self, text="Custom Time:")
        self.custom_clock_time = tk.Text(self, height=1, width=5)
        self.custom_clock_time.tag_configure("center", justify=tk.CENTER)
        self.custom_clock_time.insert("1.0", "15:00")
        self.custom_clock_time.tag_add("center", "1.0", tk.END)
        self.custom_clock_main_push_button = tk.Button(self, text="Push",
                                                       command=self.custom_clock_main_push,
                                                       background='lightblue')
        self.custom_clock_home_push_button = tk.Button(self, text="Push",
                                                       command=self.custom_clock_home_push,
                                                       background='lightblue')
        self.custom_clock_guest_push_button = tk.Button(self, text="Push",
                                                        command=self.custom_clock_guest_push,
                                                        background='lightblue')

        self.penalty_clock_minor = tk.Label(self, text="Minor Penalty:")
        temp_text = str(sbe.PENALTY_CLOCK_MINOR // 60) + ":" + str(sbe.PENALTY_CLOCK_MINOR % 60).zfill(2)
        self.penalty_clock_minor_time = tk.Label(self, text=temp_text)
        self.home_penalty_clock_minor_push_button = tk.Button(self, text="Push",
                                                              command=self.home_penalty_clock_minor_push,
                                                              background='lightblue')
        self.guest_penalty_clock_minor_push_button = tk.Button(self, text="Push",
                                                               command=self.guest_penalty_clock_minor_push,
                                                               background='lightblue')
        self.penalty_clock_major = tk.Label(self, text="Major Penalty:")
        temp_text = str(sbe.PENALTY_CLOCK_MAJOR // 60) + ":" + str(sbe.PENALTY_CLOCK_MAJOR % 60).zfill(2)
        self.penalty_clock_major_time = tk.Label(self, text=temp_text)
        self.home_penalty_clock_major_push_button = tk.Button(self, text="Push",
                                                              command=self.home_penalty_clock_major_push,
                                                              background='lightblue')
        self.guest_penalty_clock_major_push_button = tk.Button(self, text="Push",
                                                               command=self.guest_penalty_clock_major_push,
                                                               background='lightblue')
        self.penalty_clock_misconduct = tk.Label(self, text="Game Misconduct:")
        temp_text = str(sbe.PENALTY_CLOCK_MISCONDUCT // 60) + ":" + str(sbe.PENALTY_CLOCK_MISCONDUCT % 60).zfill(2)
        self.penalty_clock_misconduct_time = tk.Label(self, text=temp_text)
        self.home_penalty_clock_misconduct_push_button = tk.Button(self, text="Push",
                                                                   command=self.home_penalty_clock_misconduct_push,
                                                                   background='lightblue')
        self.guest_penalty_clock_misconduct_push_button = tk.Button(self, text="Push",
                                                                    command=self.guest_penalty_clock_misconduct_push,
                                                                    background='lightblue')

        self.penalty_clocks_clear_button = tk.Button(self, text="Clear Penalty Clocks",
                                                     command=self.penalty_clocks_clear,
                                                     background='lightblue')

        self.load_scoreboard_button = tk.Button(self, text="Load Scoreboard",
                                                command=self.load_scoreboard,
                                                background='lightblue')

        self.light_up_scoreboard_button = tk.Button(self, text="Light Up Scoreboard",
                                                    command=self.light_up_scoreboard,
                                                    background='lightblue')

        self.reset_scoreboard_button = tk.Button(self, text="Reset Scoreboard",
                                                 command=self.reset_scoreboard,
                                                 background='lightblue')

        self.reconnect_scoreboard_button = tk.Button(self, text="Reconnect Scoreboard",
                                                     command=self.reconnect_scoreboard,
                                                     background='lightblue')

        self.save_scoreboard_button = tk.Button(self, text="Save Scoreboard",
                                                command=self.save_scoreboard,
                                                background='lightblue')

        for i in range(0, 11):
            self.grid_columnconfigure(i, minsize=150)

        self.grid_columnconfigure(2, minsize=5)
        self.grid_columnconfigure(4, minsize=5)
        self.grid_columnconfigure(6, minsize=5)
        self.grid_columnconfigure(8, minsize=5)

        self.grid_columnconfigure(5, minsize=200)

        for i in range(0, 19):
            self.grid_rowconfigure(i, minsize=5)

        self.grid_rowconfigure(7, minsize=50)

        pad_x = 5
        pad_y = 5
        self.home_penalty_clock_1_clear_button.grid(row=0, column=0, padx=pad_x, pady=pad_y, sticky="we")
        self.home_penalty_clock_1.grid(row=0, column=1, padx=pad_x, pady=pad_y, sticky="we")
        self.home_name_label.grid(row=0, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock.grid(row=0, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_name_label.grid(row=0, column=7, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_1.grid(row=0, column=9, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_1_clear_button.grid(row=0, column=10, padx=pad_x, pady=pad_y, sticky="we")

        self.home_penalty_clock_2_clear_button.grid(row=1, column=0, padx=pad_x, pady=pad_y, sticky="we")
        self.home_penalty_clock_2.grid(row=1, column=1, padx=pad_x, pady=pad_y, sticky="we")
        self.home_score_minus_button.grid(row=1, column=2, padx=pad_x, pady=pad_y, sticky="we")
        self.home_score.grid(row=1, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.home_score_plus_button.grid(row=1, column=4, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_score_minus_button.grid(row=1, column=6, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_score.grid(row=1, column=7, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_score_plus_button.grid(row=1, column=8, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_2.grid(row=1, column=9, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_2_clear_button.grid(row=1, column=10, padx=pad_x, pady=pad_y, sticky="we")

        self.home_penalty_clock_3_clear_button.grid(row=2, column=0, padx=pad_x, pady=pad_y, sticky="we")
        self.home_penalty_clock_3.grid(row=2, column=1, padx=pad_x, pady=pad_y, sticky="we")
        self.period_minus_button.grid(row=2, column=4, padx=pad_x, pady=pad_y, sticky="we")
        self.period.grid(row=2, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.period_plus_button.grid(row=2, column=6, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_3.grid(row=2, column=9, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_3_clear_button.grid(row=2, column=10, padx=pad_x, pady=pad_y, sticky="we")

        # Penalty Clock 4 changed to row 4 when clock, score, and period font made larger
        self.home_penalty_clock_4_clear_button.grid(row=4, column=0, padx=pad_x, pady=pad_y, sticky="we")
        self.home_penalty_clock_4.grid(row=4, column=1, padx=pad_x, pady=pad_y, sticky="we")
        self.scoreboard_messages.grid(row=3, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_4.grid(row=4, column=9, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_4_clear_button.grid(row=4, column=10, padx=pad_x, pady=pad_y, sticky="we")

        self.main_clock_start_button.grid(row=4, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.horn_button.grid(row=4, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_stop_button.grid(row=4, column=7, padx=pad_x, pady=pad_y, sticky="we")

        self.penalty_clocks_enabled_button.grid(row=6, column=5, padx=pad_x, pady=pad_y, sticky="we")

        self.config_separator.grid(row=7, column=0, columnspan=11, padx=pad_x, pady=pad_y, sticky="we")

        self.main_clock_warm_up.grid(row=8, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_warm_up_push_button.grid(row=8, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_warm_up_time.grid(row=8, column=7, padx=pad_x, pady=pad_y, sticky="we")

        self.main_clock_period.grid(row=9, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_period_push_button.grid(row=9, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_period_time.grid(row=9, column=7, padx=pad_x, pady=pad_y, sticky="we")

        self.main_clock_intermission.grid(row=10, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_intermission_push_button.grid(row=10, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_intermission_time.grid(row=10, column=7, padx=pad_x, pady=pad_y, sticky="we")

        self.main_clock_overtime.grid(row=11, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_overtime_push_button.grid(row=11, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.main_clock_overtime_time.grid(row=11, column=7, padx=pad_x, pady=pad_y, sticky="we")

        self.main_clock_clear_button.grid(row=12, column=5, padx=pad_x, pady=pad_y, sticky="we")

        self.custom_clock_home_push_button.grid(row=13, column=0, padx=pad_x, pady=pad_y, sticky="we")
        self.custom_clock.grid(row=13, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.custom_clock_main_push_button.grid(row=13, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.custom_clock_time.grid(row=13, column=7, padx=pad_x, pady=pad_y, sticky="we")
        self.custom_clock_guest_push_button.grid(row=13, column=10, padx=pad_x, pady=pad_y, sticky="we")

        self.home_penalty_clock_minor_push_button.grid(row=14, column=0, padx=pad_x, pady=pad_y, sticky="we")
        self.penalty_clock_minor.grid(row=14, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.penalty_clock_minor_time.grid(row=14, column=7, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_minor_push_button.grid(row=14, column=10, padx=pad_x, pady=pad_y, sticky="we")

        self.home_penalty_clock_major_push_button.grid(row=15, column=0, padx=pad_x, pady=pad_y, sticky="we")
        self.penalty_clock_major.grid(row=15, column=3, padx=pad_x, pady=pad_y, sticky="we")
        self.penalty_clock_major_time.grid(row=15, column=7, padx=pad_x, pady=pad_y, sticky="we")
        self.guest_penalty_clock_major_push_button.grid(row=15, column=10, padx=pad_x, pady=pad_y, sticky="we")

        # self.home_penalty_clock_misconduct_push_button.grid(row=16, column=0, padx=pad_x, pady=pad_y, sticky="we")
        # self.penalty_clock_misconduct.grid(row=16, column=3, padx=pad_x, pady=pad_y, sticky="we")
        # self.penalty_clock_misconduct_time.grid(row=16, column=7, padx=pad_x, pady=pad_y, sticky="we")
        # self.guest_penalty_clock_misconduct_push_button.grid(row=16, column=10, padx=pad_x, pady=pad_y, sticky="we")

        # self.penalty_clocks_clear_button.grid(row=17, column=5, padx=pad_x, pady=pad_y, sticky="we")

        self.load_scoreboard_button.grid(row=18, column=0, padx=pad_x, pady=pad_y, sticky="we")
        self.light_up_scoreboard_button.grid(row=18, column=1, padx=pad_x, pady=pad_y, sticky="we")
        self.reset_scoreboard_button.grid(row=18, column=5, padx=pad_x, pady=pad_y, sticky="we")
        self.reconnect_scoreboard_button.grid(row=18, column=9, padx=pad_x, pady=pad_y, sticky="we")
        self.save_scoreboard_button.grid(row=18, column=10, padx=pad_x, pady=pad_y, sticky="we")

    def connect_m9_2(self):
        self.socket_m9_2 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.socket_m9_2_connected = True
            self.socket_m9_2.settimeout(2)
            self.socket_m9_2.connect((self.socket_m9_2_ip_address, self.socket_m9_2_port))
            self.socket_m9_2.settimeout(None)
        except socket.error as msg:
            self.socket_m9_2_connected = False

    def connect_m12_5(self):
        self.socket_m12_5 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.socket_m12_5_connected = True
            self.socket_m12_5.settimeout(2)
            self.socket_m12_5.connect((self.socket_m12_5_ip_address, self.socket_m12_5_port))
            self.socket_m12_5.settimeout(None)
        except socket.error as msg:
            self.socket_m12_5_connected = False

    def reconnect_scoreboard(self):
        if not self.socket_m9_2_connected:
            # Try to reconnect
            self.connect_m9_2()

        if not self.socket_m12_5_connected:
            # Try to reconnect
            self.connect_m12_5()

    def main_clock_start(self):
        self.main_clock_enabled = True
        scoreboard.update_scoreboard_with_timer()

    def main_clock_stop(self):
        self.main_clock_enabled = False
        # Stop the job if one is running or waiting
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        scoreboard.update_scoreboard()

    def toggle_main_clock_using_keypress(self, event):
        if self.main_clock_enabled:
            # Stop the clock
            self.main_clock_stop()
        else:
            # Start the clock
            self.main_clock_start()

    def start_main_clock_using_keypress(self, event):
        if not self.main_clock_enabled:
            # Start the clock
            self.main_clock_start()

    def stop_main_clock_using_keypress(self, event):
        if self.main_clock_enabled:
            # Stop the clock
            self.main_clock_stop()

    def home_penalty_clock_1_clear(self):
        self.scoreboard_backend.clear_penalty_clock(home=True, number=1)
        self.update_scoreboard()

    def home_penalty_clock_2_clear(self):
        self.scoreboard_backend.clear_penalty_clock(home=True, number=2)
        self.update_scoreboard()

    def home_penalty_clock_3_clear(self):
        self.scoreboard_backend.clear_penalty_clock(home=True, number=3)
        self.update_scoreboard()

    def home_penalty_clock_4_clear(self):
        self.scoreboard_backend.clear_penalty_clock(home=True, number=4)
        self.update_scoreboard()

    def guest_penalty_clock_1_clear(self):
        self.scoreboard_backend.clear_penalty_clock(home=False, number=1)
        self.update_scoreboard()

    def guest_penalty_clock_2_clear(self):
        self.scoreboard_backend.clear_penalty_clock(home=False, number=2)
        self.update_scoreboard()

    def guest_penalty_clock_3_clear(self):
        self.scoreboard_backend.clear_penalty_clock(home=False, number=3)
        self.update_scoreboard()

    def guest_penalty_clock_4_clear(self):
        self.scoreboard_backend.clear_penalty_clock(home=False, number=4)
        self.update_scoreboard()

    def horn_on_press(self, event):
        self.scoreboard_backend.horn = True
        self.horn_button.config(activebackground="red")
        # Immediately start the horn
        self.update_scoreboard()

    def horn_on_release(self, event):
        self.scoreboard_backend.horn = False
        self.horn_button.config(activebackground=self.default_bg)
        # Immediately stop the horn
        self.update_scoreboard()

    def home_score_minus(self):
        self.scoreboard_backend.change_home_score(-1)
        self.update_scoreboard()
        # self.home_score_text.set(str(self.scoreboard_backend.home_score))

    def home_score_plus(self):
        self.scoreboard_backend.change_home_score(1)
        self.update_scoreboard()
        # self.home_score_text.set(str(self.scoreboard_backend.home_score))

    def guest_score_minus(self):
        self.scoreboard_backend.change_guest_score(-1)
        self.update_scoreboard()
        # self.guest_score_text.set(str(self.scoreboard_backend.guest_score))

    def guest_score_plus(self):
        self.scoreboard_backend.change_guest_score(1)
        self.update_scoreboard()
        # self.guest_score_text.set(str(self.scoreboard_backend.guest_score))

    def period_minus(self):
        self.scoreboard_backend.change_period(-1)
        self.update_scoreboard()
        # self.period_text.set(str(self.scoreboard_backend.period))

    def period_plus(self):
        self.scoreboard_backend.change_period(1)
        self.update_scoreboard()
        # self.period_text.set(str(self.scoreboard_backend.period))

    def enable_disable_penalty_clocks(self):
        self.scoreboard_backend.toggle_penalty_clocks_enabled()
        if self.scoreboard_backend.penalty_clocks_enabled:
            self.penalty_clocks_enabled_text.set("Disable Penalty Clocks")
        else:
            self.penalty_clocks_enabled_text.set("Enable Penalty Clocks")

    def main_clock_warm_up_push(self):
        if self.scoreboard_backend.main_clock == 0:
            self.scoreboard_backend.set_main_clock(sbe.MAIN_CLOCK_WARM_UP)
            self.update_scoreboard()

    def main_clock_period_push(self):
        if self.scoreboard_backend.main_clock == 0:
            self.scoreboard_backend.set_main_clock(sbe.MAIN_CLOCK_PERIOD)
            self.update_scoreboard()

    def main_clock_intermission_push(self):
        if self.scoreboard_backend.main_clock == 0:
            self.scoreboard_backend.set_main_clock(sbe.MAIN_CLOCK_INTERMISSION)
            self.update_scoreboard()

    def main_clock_overtime_push(self):
        if self.scoreboard_backend.main_clock == 0:
            self.scoreboard_backend.set_main_clock(sbe.MAIN_CLOCK_OVERTIME)
            self.update_scoreboard()

    def main_clock_clear(self):
        if not self.main_clock_enabled:
            self.scoreboard_backend.set_main_clock(0)
            self.scoreboard_backend.auto_horn_sounded = True
            self.update_scoreboard()

    def custom_clock_main_push(self):
        if self.scoreboard_backend.main_clock == 0:
            tmp = self.custom_clock_time.get("1.0", tk.END)
            if tmp.strip() == "":
                self.custom_clock_time.insert("1.0", "15:00")
                tmp = "00:00"
            elif ":" not in tmp:
                self.custom_clock_time.insert("1.0", "15:00")
                tmp = "00:00"
            else:
                # Center the custom time in case it got changed
                self.custom_clock_time.tag_add("center", "1.0", tk.END)
            tmp_split = tmp.split(":")
            custom_time_in_seconds = (int(tmp_split[0]) * 60) + int(tmp_split[1])
            self.scoreboard_backend.set_main_clock(seconds=custom_time_in_seconds)
            self.update_scoreboard()

    def custom_clock_home_push(self):
        tmp = self.custom_clock_time.get("1.0", tk.END)
        if tmp.strip() == "":
            self.custom_clock_time.insert("1.0", "15:00")
            tmp = "00:00"
        elif ":" not in tmp:
            self.custom_clock_time.insert("1.0", "15:00")
            tmp = "00:00"
        else:
            # Center the custom time in case it got changed
            self.custom_clock_time.tag_add("center", "1.0", tk.END)
        tmp_split = tmp.split(":")
        custom_time_in_seconds = (int(tmp_split[0]) * 60) + int(tmp_split[1])
        self.scoreboard_backend.set_penalty_clock(home=True, seconds=custom_time_in_seconds)
        self.update_scoreboard()

    def custom_clock_guest_push(self):
        tmp = self.custom_clock_time.get("1.0", tk.END)
        if tmp.strip() == "":
            self.custom_clock_time.insert("1.0", "15:00")
            tmp = "00:00"
        elif ":" not in tmp:
            self.custom_clock_time.insert("1.0", "15:00")
            tmp = "00:00"
        else:
            # Center the custom time in case it got changed
            self.custom_clock_time.tag_add("center", "1.0", tk.END)
        tmp_split = tmp.split(":")
        custom_time_in_seconds = (int(tmp_split[0]) * 60) + int(tmp_split[1])
        self.scoreboard_backend.set_penalty_clock(home=False, seconds=custom_time_in_seconds)
        self.update_scoreboard()

    def home_penalty_clock_minor_push(self):
        self.scoreboard_backend.set_penalty_clock(home=True, seconds=sbe.PENALTY_CLOCK_MINOR)
        self.update_scoreboard()

    def guest_penalty_clock_minor_push(self):
        self.scoreboard_backend.set_penalty_clock(home=False, seconds=sbe.PENALTY_CLOCK_MINOR)
        self.update_scoreboard()

    def home_penalty_clock_major_push(self):
        self.scoreboard_backend.set_penalty_clock(home=True, seconds=sbe.PENALTY_CLOCK_MAJOR)
        self.update_scoreboard()

    def guest_penalty_clock_major_push(self):
        self.scoreboard_backend.set_penalty_clock(home=False, seconds=sbe.PENALTY_CLOCK_MAJOR)
        self.update_scoreboard()

    def home_penalty_clock_misconduct_push(self):
        self.scoreboard_backend.set_penalty_clock(home=True, seconds=sbe.PENALTY_CLOCK_MISCONDUCT)
        self.update_scoreboard()

    def guest_penalty_clock_misconduct_push(self):
        self.scoreboard_backend.set_penalty_clock(home=False, seconds=sbe.PENALTY_CLOCK_MISCONDUCT)
        self.update_scoreboard()

    def penalty_clocks_clear(self):
        if self.scoreboard_backend.main_clock == 0:
            self.scoreboard_backend.home_penalty_clocks.clear()
            self.scoreboard_backend.guest_penalty_clocks.clear()
            self.update_scoreboard()

    def reset_scoreboard(self):
        if self.scoreboard_backend.main_clock == 0:
            self.main_clock_clear()
            self.penalty_clocks_clear()
            self.scoreboard_backend.period = 1
            self.scoreboard_backend.home_score = 0
            self.scoreboard_backend.guest_score = 0
            if self._job is not None:
                self.after_cancel(self._job)
                self._job = None
            self.update_scoreboard()

    def load_scoreboard(self):
        user_save_file = open("user_saved_data.bin", mode="rb")
        self.scoreboard_backend = pickle.load(user_save_file)
        user_save_file.close()
        self.update_scoreboard()

    def save_scoreboard(self):
        user_save_file = open("user_saved_data.bin", mode="wb")
        pickle.dump(self.scoreboard_backend, user_save_file)
        user_save_file.close()

    def light_up_scoreboard(self):
        if not self.main_clock_enabled:
            # SMP Control Module 1 (M9-2)
            self.data_m9_2[11] = scoreboard.int_to_smp_8_seg_main_tens[11]  # Main Clock: 10 Minutes
            self.data_m9_2[10] = scoreboard.int_to_smp_8_seg[8]  # Main Clock: Minutes
            self.data_m9_2[7] = scoreboard.int_to_smp_8_seg[8]  # Main Clock: 10 Seconds
            self.data_m9_2[6] = scoreboard.int_to_smp_8_seg[8]  # Main Clock: Seconds
            self.data_m9_2[1] = int("10000000", 2)  # Home Score: 100
            self.data_m9_2[2] = scoreboard.int_to_smp_8_seg[8]  # Home Score: 10
            self.data_m9_2[5] = scoreboard.int_to_smp_8_seg[8]  # Home Score: 1
            self.data_m9_2[1] = self.data_m9_2[1] + int("00000001", 2)  # Guest Score: 100
            self.data_m9_2[0] = scoreboard.int_to_smp_8_seg[8]  # Guest Score: 10
            self.data_m9_2[4] = scoreboard.int_to_smp_8_seg[8]  # Guest Score: 1
            self.data_m9_2[8] = scoreboard.int_to_smp_8_seg[8]  # Period
            self.data_m9_2[11] = self.data_m9_2[11] + int("00001110", 2)  # Misc Lights - No Horn
            # SMP Control Module 2 (M12-5)
            self.data_m12_5[11] = scoreboard.int_to_smp_8_seg[8]  # Home Penalty Clock 1: Minutes
            self.data_m12_5[10] = scoreboard.int_to_smp_8_seg[8]  # Home Penalty Clock 1: 10 Seconds
            self.data_m12_5[9] = scoreboard.int_to_smp_8_seg[8]  # Home Penalty Clock 1: Seconds
            self.data_m12_5[2] = scoreboard.int_to_smp_8_seg[8]  # Home Penalty Clock 2: Minutes
            self.data_m12_5[1] = scoreboard.int_to_smp_8_seg[8]  # Home Penalty Clock 2: 10 Seconds
            self.data_m12_5[0] = scoreboard.int_to_smp_8_seg[8]  # Home Penalty Clock 2: Seconds
            self.data_m12_5[8] = scoreboard.int_to_smp_8_seg[8]  # Guest Penalty Clock 1: Minutes
            self.data_m12_5[7] = scoreboard.int_to_smp_8_seg[8]  # Guest Penalty Clock 1: 10 Seconds
            self.data_m12_5[6] = scoreboard.int_to_smp_8_seg[8]  # Guest Penalty Clock 1: Seconds
            self.data_m12_5[5] = scoreboard.int_to_smp_8_seg[8]  # Guest Penalty Clock 2: Minutes
            self.data_m12_5[4] = scoreboard.int_to_smp_8_seg[8]  # Guest Penalty Clock 2: 10 Seconds
            self.data_m12_5[3] = scoreboard.int_to_smp_8_seg[8]  # Guest Penalty Clock 2: Seconds

            # Send the data to the SMP receivers via sockets
            self.send_data_via_sockets()

    def update_scoreboard_with_timer(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        self._job = self.after(1000, self.update_scoreboard_with_timer)
        if self.main_clock_enabled:
            self.scoreboard_backend.update_clocks()
        self.update_scoreboard()

    def update_scoreboard(self):
        if self.scoreboard_backend.main_clock == 0:
            self.main_clock_enabled = False
            if not self.scoreboard_backend.auto_horn_sounded:
                self.scoreboard_backend.auto_horn_sounded = True
                self.scoreboard_backend.horn = True
                self.update_scoreboard()
                time.sleep(self.HORN_SOUND_TIME)
                self.scoreboard_backend.horn = False
                self.update_scoreboard()
        self.main_clock_text.set(str(self.scoreboard_backend.main_clock // 60) + ":" +
                                 str(self.scoreboard_backend.main_clock % 60).zfill(2))
        self.home_score_text.set(str(self.scoreboard_backend.home_score))
        self.guest_score_text.set(str(self.scoreboard_backend.guest_score))
        self.period_text.set(str(self.scoreboard_backend.period))
        if len(self.scoreboard_backend.home_penalty_clocks) > 0:
            self.home_penalty_clock_1_text.set(str(self.scoreboard_backend.home_penalty_clocks[0] // 60) + ":" +
                                               str(self.scoreboard_backend.home_penalty_clocks[0] % 60).zfill(2))
        else:
            self.home_penalty_clock_1_text.set("")
        if len(self.scoreboard_backend.home_penalty_clocks) > 1:
            self.home_penalty_clock_2_text.set(str(self.scoreboard_backend.home_penalty_clocks[1] // 60) + ":" +
                                               str(self.scoreboard_backend.home_penalty_clocks[1] % 60).zfill(2))
        else:
            self.home_penalty_clock_2_text.set("")
        if len(self.scoreboard_backend.home_penalty_clocks) > 2:
            self.home_penalty_clock_3_text.set(str(self.scoreboard_backend.home_penalty_clocks[2] // 60) + ":" +
                                               str(self.scoreboard_backend.home_penalty_clocks[2] % 60).zfill(2))
        else:
            self.home_penalty_clock_3_text.set("")
        if len(self.scoreboard_backend.home_penalty_clocks) > 3:
            self.home_penalty_clock_4_text.set(str(self.scoreboard_backend.home_penalty_clocks[3] // 60) + ":" +
                                               str(self.scoreboard_backend.home_penalty_clocks[3] % 60).zfill(2))
        else:
            self.home_penalty_clock_4_text.set("")
        if len(self.scoreboard_backend.guest_penalty_clocks) > 0:
            self.guest_penalty_clock_1_text.set(str(self.scoreboard_backend.guest_penalty_clocks[0] // 60) + ":" +
                                                str(self.scoreboard_backend.guest_penalty_clocks[0] % 60).zfill(2))
        else:
            self.guest_penalty_clock_1_text.set("")
        if len(self.scoreboard_backend.guest_penalty_clocks) > 1:
            self.guest_penalty_clock_2_text.set(str(self.scoreboard_backend.guest_penalty_clocks[1] // 60) + ":" +
                                                str(self.scoreboard_backend.guest_penalty_clocks[1] % 60).zfill(2))
        else:
            self.guest_penalty_clock_2_text.set("")
        if len(self.scoreboard_backend.guest_penalty_clocks) > 2:
            self.guest_penalty_clock_3_text.set(str(self.scoreboard_backend.guest_penalty_clocks[2] // 60) + ":" +
                                                str(self.scoreboard_backend.guest_penalty_clocks[2] % 60).zfill(2))
        else:
            self.guest_penalty_clock_3_text.set("")
        if len(self.scoreboard_backend.guest_penalty_clocks) > 3:
            self.guest_penalty_clock_4_text.set(str(self.scoreboard_backend.guest_penalty_clocks[3] // 60) + ":" +
                                                str(self.scoreboard_backend.guest_penalty_clocks[3] % 60).zfill(2))
        else:
            self.guest_penalty_clock_4_text.set("")

        # Convert the scoreboard values to SMP Scoreboard bytes
        self.convert_scoreboard_values_to_bytes()
        # Send the data to the SMP receivers via sockets
        self.send_data_via_sockets()

    def convert_scoreboard_values_to_bytes(self):
        # M9-2
        # HSPI = Top:
        # --------------
        # 1:self.data_m9_2[11] Misc+10Min
        # 2:self.data_m9_2[10] Min
        # 3:self.data_m9_2[9]  <Empty>
        # 4:self.data_m9_2[8]  Period
        # 5:self.data_m9_2[7]  10Sec
        # 6:self.data_m9_2[6]  1Sec

        # VSPI = Bottom:
        # --------------
        # 1:self.data_m9_2[5]  HomeScore1s
        # 2:self.data_m9_2[4]  GuestScore1s
        # 3:self.data_m9_2[3]  <Empty>
        # 4:self.data_m9_2[2]  GuestScore10s
        # 5:self.data_m9_2[1]  HomeScore100 + GuestScore100
        # 6:self.data_m9_2[0]  HomeScore10s

        # M12-5
        # HSPI = Top:
        # --------------
        # 1:self.data_m12_5[11] HomePenalty_1_Min
        # 2:self.data_m12_5[10] HomePenalty_1_10Sec
        # 3:self.data_m12_5[9]  HomePenalty_1_1Sec
        # 4:self.data_m12_5[8]  GuestPenalty_2_1Sec
        # 5:self.data_m12_5[7]  GuestPenalty_2_10Sec
        # 6:self.data_m12_5[6]  GuestPenalty_2_Min

        # VSPI = Bottom:
        # --------------
        # 1:self.data_m12_5[5]  GuestPenalty_1_1Sec
        # 2:self.data_m12_5[4]  GuestPenalty_1_10Sec
        # 3:self.data_m12_5[3]  GuestPenalty_1_Min
        # 4:self.data_m12_5[2]  HomePenalty_2_Min
        # 5:self.data_m12_5[1]  HomePenalty_2_10Sec
        # 6:self.data_m12_5[0]  HomePenalty_2_1Sec

        # SMP Control Module 1 (M9-2)
        if self.scoreboard_backend.main_clock == 0:
            self.data_m9_2[11] = scoreboard.int_to_smp_8_seg_main_tens[10]  # Main Clock: 10 Minutes
            self.data_m9_2[10] = scoreboard.int_to_smp_8_seg[0]  # Main Clock: Minutes - Leave 0
            self.data_m9_2[7] = scoreboard.int_to_smp_8_seg[0]  # Main Clock: 10 Seconds - Leave 0
            self.data_m9_2[6] = scoreboard.int_to_smp_8_seg[0]  # Main Clock: Seconds - Leave 0
        else:
            self.data_m9_2[11] = scoreboard.int_to_smp_8_seg_main_tens[(self.scoreboard_backend.main_clock // 60) // 10]  # Main Clock: 10 Minutes
            self.data_m9_2[10] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.main_clock // 60) % 10]  # Main Clock: Minutes
            self.data_m9_2[7] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.main_clock % 60) // 10]  # Main Clock: 10 Seconds
            self.data_m9_2[6] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.main_clock % 60) % 10]  # Main Clock: Seconds

        if (self.scoreboard_backend.home_score // 100) == 1:
            self.data_m9_2[1] = int("10000000", 2)  # Home Score: 100
        if ((self.scoreboard_backend.home_score % 100) // 10) == 0:
            self.data_m9_2[0] = scoreboard.int_to_smp_8_seg_home_tens[10]  # Home Score: 10
        else:
            self.data_m9_2[0] = scoreboard.int_to_smp_8_seg_home_tens[(self.scoreboard_backend.home_score % 100) // 10]  # Home Score: 10
        self.data_m9_2[5] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.home_score % 100) % 10]  # Home Score: 1
        if (self.scoreboard_backend.guest_score // 100) == 1:
            self.data_m9_2[1] = self.data_m9_2[1] + int("00000001", 2)  # Guest Score: 100
        if ((self.scoreboard_backend.guest_score % 100) // 10) == 0:
            self.data_m9_2[2] = scoreboard.int_to_smp_8_seg[10]  # Guest Score: 10
        else:
            self.data_m9_2[2] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.guest_score % 100) // 10]  # Guest Score: 10
        self.data_m9_2[4] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.guest_score % 100) % 10]  # Guest Score: 1
        self.data_m9_2[8] = scoreboard.int_to_smp_8_seg[self.scoreboard_backend.period]  # Period
        if self.scoreboard_backend.horn:
            self.data_m9_2[11] = self.data_m9_2[11] + int("00000001", 2)  # Misc Lights - Horn
        else:
            self.data_m9_2[11] = self.data_m9_2[11] + int("00000000", 2)  # Misc Lights - No Horn

        # SMP Control Module 2 (M12-5)
        if len(self.scoreboard_backend.home_penalty_clocks) > 0:
            if self.scoreboard_backend.home_penalty_clocks[0] == 0:
                self.data_m12_5[11] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 1: Minutes
                self.data_m12_5[10] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 1: 10 Seconds
                self.data_m12_5[9] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 1: Seconds
            else:
                self.data_m12_5[11] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.home_penalty_clocks[0] // 60)]  # Home Penalty Clock 1: Minutes
                self.data_m12_5[10] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.home_penalty_clocks[0] % 60) // 10]  # Home Penalty Clock 1: 10 Seconds
                self.data_m12_5[9] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.home_penalty_clocks[0] % 60) % 10]  # Home Penalty Clock 1: Seconds
        else:
            self.data_m12_5[11] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 1: Minutes
            self.data_m12_5[10] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 1: 10 Seconds
            self.data_m12_5[9] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 1: Seconds

        if len(self.scoreboard_backend.home_penalty_clocks) > 1:
            if self.scoreboard_backend.home_penalty_clocks[1] == 0:
                self.data_m12_5[2] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 2: Minutes
                self.data_m12_5[1] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 2: 10 Seconds
                self.data_m12_5[0] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 2: Seconds
            else:
                self.data_m12_5[2] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.home_penalty_clocks[1] // 60)]  # Home Penalty Clock 2: Minutes
                self.data_m12_5[1] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.home_penalty_clocks[1] % 60) // 10]  # Home Penalty Clock 2: 10 Seconds
                self.data_m12_5[0] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.home_penalty_clocks[1] % 60) % 10]  # Home Penalty Clock 2: Seconds
        else:
            self.data_m12_5[2] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 2: Minutes
            self.data_m12_5[1] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 2: 10 Seconds
            self.data_m12_5[0] = scoreboard.int_to_smp_8_seg[10]  # Home Penalty Clock 2: Seconds

        if len(self.scoreboard_backend.guest_penalty_clocks) > 0:
            if self.scoreboard_backend.guest_penalty_clocks[0] == 0:
                self.data_m12_5[3] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 1: Minutes
                self.data_m12_5[4] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 1: 10 Seconds
                self.data_m12_5[5] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 1: Seconds
            else:
                self.data_m12_5[3] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.guest_penalty_clocks[0] // 60)]  # Guest Penalty Clock 1: Minutes
                self.data_m12_5[4] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.guest_penalty_clocks[0] % 60) // 10]  # Guest Penalty Clock 1: 10 Seconds
                self.data_m12_5[5] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.guest_penalty_clocks[0] % 60) % 10]  # Guest Penalty Clock 1: Seconds
        else:
            self.data_m12_5[3] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 1: Minutes
            self.data_m12_5[4] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 1: 10 Seconds
            self.data_m12_5[5] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 1: Seconds

        if len(self.scoreboard_backend.guest_penalty_clocks) > 1:
            if self.scoreboard_backend.guest_penalty_clocks[1] == 0:
                self.data_m12_5[6] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 2: Minutes
                self.data_m12_5[7] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 2: 10 Seconds
                self.data_m12_5[8] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 2: Seconds
            else:
                self.data_m12_5[6] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.guest_penalty_clocks[1] // 60)]  # Guest Penalty Clock 2: Minutes
                self.data_m12_5[7] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.guest_penalty_clocks[1] % 60) // 10]  # Guest Penalty Clock 2: 10 Seconds
                self.data_m12_5[8] = scoreboard.int_to_smp_8_seg[(self.scoreboard_backend.guest_penalty_clocks[1] % 60) % 10]  # Guest Penalty Clock 2: Seconds
        else:
            self.data_m12_5[6] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 2: Minutes
            self.data_m12_5[7] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 2: 10 Seconds
            self.data_m12_5[8] = scoreboard.int_to_smp_8_seg[10]  # Guest Penalty Clock 2: Seconds

    def send_data_via_sockets(self):
        if self.socket_m9_2_connected:
            try:
                self.socket_m9_2.send("[".encode())
            except socket.error as msg:
                self.socket_m9_2_connected = False
        if self.socket_m12_5_connected:
            try:
                self.socket_m12_5.send("[".encode())
            except socket.error as msg:
                self.socket_m12_5_connected = False
        if self.socket_m9_2_connected and self.socket_m12_5_connected:
            time.sleep(self.SOCKETS_SEND_DELAY_TIME)
            for i in range(0, 12):
                self.socket_m9_2.send(self.data_m9_2[i].to_bytes(length=1, byteorder="little", signed=False))
                self.socket_m12_5.send(self.data_m12_5[i].to_bytes(length=1, byteorder="little", signed=False))
                time.sleep(self.SOCKETS_SEND_DELAY_TIME)
            self.socket_m9_2.send("]".encode())
            self.socket_m12_5.send("]".encode())
            # time.sleep(self.SOCKETS_SEND_DELAY_TIME)
        elif self.socket_m9_2_connected:
            time.sleep(self.SOCKETS_SEND_DELAY_TIME)
            for i in range(0, 12):
                self.socket_m9_2.send(self.data_m9_2[i].to_bytes(length=1, byteorder="little", signed=False))
                time.sleep(self.SOCKETS_SEND_DELAY_TIME)
            self.socket_m9_2.send("]".encode())
            # time.sleep(self.SOCKETS_SEND_DELAY_TIME)
        elif self.socket_m12_5_connected:
            time.sleep(self.SOCKETS_SEND_DELAY_TIME)
            for i in range(0, 12):
                self.socket_m12_5.send(self.data_m12_5[i].to_bytes(length=1, byteorder="little", signed=False))
                time.sleep(self.SOCKETS_SEND_DELAY_TIME)
            self.socket_m12_5.send("]".encode())
            # time.sleep(self.SOCKETS_SEND_DELAY_TIME)

        if scoreboard.socket_m9_2_connected & scoreboard.socket_m12_5_connected:
            scoreboard.scoreboard_messages.config(text="Connected (M9-2 & M12-5)")
        elif scoreboard.socket_m9_2_connected:
            scoreboard.scoreboard_messages.config(text="Connected (M9-2 Only)")
        elif scoreboard.socket_m12_5_connected:
            scoreboard.scoreboard_messages.config(text="Connected (M12-5 Only)")
        else:
            scoreboard.scoreboard_messages.config(text="Not Connected")

    def turn_off_scoreboard_via_sockets(self):
        if self.socket_m9_2_connected and self.socket_m12_5_connected:
            self.socket_m9_2.send("[".encode())
            self.socket_m12_5.send("[".encode())
            time.sleep(self.SOCKETS_SEND_DELAY_TIME)
            for i in range(0, 12):
                self.socket_m9_2.send(int(0).to_bytes(length=1, byteorder="little", signed=False))
                self.socket_m12_5.send(int(0).to_bytes(length=1, byteorder="little", signed=False))
                time.sleep(self.SOCKETS_SEND_DELAY_TIME)
            self.socket_m9_2.send("]".encode())
            self.socket_m12_5.send("]".encode())
            # time.sleep(self.SOCKETS_SEND_DELAY_TIME)

    def test_scoreboard_via_sockets(self):
        # self.data_m9_2[11] = scoreboard.int_to_smp_8_seg_main_tens[10]   # Main Clock: 10 Minutes
        # self.data_m9_2[10] = scoreboard.int_to_smp_8_seg[10]   # Main Clock: Minutes LGFEDCBA
        # self.data_m9_2[7] = int("01000000", 2)   # Main Clock: 10 Seconds L
        # self.data_m9_2[6] = scoreboard.int_to_smp_8_seg[10]   # Main Clock: Seconds

        i = 0
        for i in range(0, 11):
            self.data_m9_2[i] = scoreboard.int_to_smp_8_seg[10]
            self.data_m12_5[i] = scoreboard.int_to_smp_8_seg[10]

        i = 11
        while 1 == 1:
            i = i + 1
            if i > 11:
                i = 0
                self.data_m9_2[11] = scoreboard.int_to_smp_8_seg[10]
                self.data_m12_5[11] = scoreboard.int_to_smp_8_seg[10]
            else:
                self.data_m9_2[i - 1] = scoreboard.int_to_smp_8_seg[10]
                self.data_m12_5[i - 1] = scoreboard.int_to_smp_8_seg[10]
            self.data_m9_2[i] = scoreboard.int_to_smp_8_seg[8]
            self.send_data_via_sockets()
            time.sleep(5)

    def on_closing(self):
        self.turn_off_scoreboard_via_sockets()
        auto_save_file = open("auto_saved_data.bin", mode="wb")
        pickle.dump(self.scoreboard_backend, auto_save_file)
        auto_save_file.close()
        self.socket_m9_2.close()
        self.socket_m12_5.close()
        self.destroy()


if __name__ == "__main__":
    smp_sbe = sbe.ScoreboardBackend()
    scoreboard = Scoreboard(smp_sbe)
    scoreboard.protocol("WM_DELETE_WINDOW", scoreboard.on_closing)
    # scoreboard.socket_m9_2.connect(("192.168.7.3", 994))
    # scoreboard.socket_m12_5.connect(("192.168.7.4", 994))
    scoreboard.socket_m9_2_ip_address = "192.168.7.3"
    scoreboard.socket_m9_2_port = 994
    scoreboard.connect_m9_2()
    scoreboard.socket_m12_5_ip_address = "192.168.7.4"
    scoreboard.socket_m12_5_port = 994
    scoreboard.connect_m12_5()
    # self._job = scoreboard.after(1000, scoreboard.update_scoreboard_with_timer())

    if scoreboard.socket_m9_2_connected & scoreboard.socket_m12_5_connected:
        scoreboard.scoreboard_messages.config(text="Connected (M9-2 & M12-5)")
    elif scoreboard.socket_m9_2_connected:
        scoreboard.scoreboard_messages.config(text="Connected (M9-2 Only)")
    elif scoreboard.socket_m12_5_connected:
        scoreboard.scoreboard_messages.config(text="Connected (M12-5 Only)")
    else:
        scoreboard.scoreboard_messages.config(text="Not Connected")

    scoreboard.bind("<space>", scoreboard.toggle_main_clock_using_keypress)
    scoreboard.bind("<Left>", scoreboard.stop_main_clock_using_keypress)
    scoreboard.bind("<Right>", scoreboard.start_main_clock_using_keypress)

    # auto_save_file = open("auto_saved_data.bin", mode="rb")
    # scoreboard.scoreboard_backend = pickle.load(auto_save_file)
    # auto_save_file.close()

    scoreboard.update_scoreboard()
    # scoreboard.test_scoreboard_via_sockets()
    scoreboard.mainloop()
