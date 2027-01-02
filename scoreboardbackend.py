import configparser

MAIN_CLOCK_MAX = 2399  # (39 * 60) + 59 => 39:59
PENALTY_CLOCK_MAX = 599  # (9 * 60) + 59 => 9:59
PERIOD_MAX = 9
SCORE_MAX = 199

MAIN_CLOCK_WARM_UP = 300  # (5 * 60) => 5:00
MAIN_CLOCK_PERIOD = 900  # (15 * 60) => 15:00
MAIN_CLOCK_INTERMISSION = 60  # (1 * 60) => 1:00
MAIN_CLOCK_OVERTIME = 300  # (5 * 60) => 5:00

PENALTY_CLOCK_MINOR = 90  # (1.5 * 60) => 1:30
PENALTY_CLOCK_MAJOR = 300  # (5 * 60) => 5:00
PENALTY_CLOCK_MISCONDUCT = 600  # (10 * 60) => 10:00


class ScoreboardBackend:
    def __init__(self):
        global MAIN_CLOCK_WARM_UP
        global MAIN_CLOCK_PERIOD
        global MAIN_CLOCK_INTERMISSION
        global MAIN_CLOCK_OVERTIME
        global PENALTY_CLOCK_MINOR
        global PENALTY_CLOCK_MAJOR
        global PENALTY_CLOCK_MISCONDUCT

        # Get the values from the config.ini file
        config = configparser.ConfigParser()
        config.read('clock_config.ini')
        MAIN_CLOCK_WARM_UP = config['DEFAULT'].getint('MAIN_CLOCK_WARM_UP')
        MAIN_CLOCK_PERIOD = config['DEFAULT'].getint('MAIN_CLOCK_PERIOD')
        MAIN_CLOCK_INTERMISSION = config['DEFAULT'].getint('MAIN_CLOCK_INTERMISSION')
        MAIN_CLOCK_OVERTIME = config['DEFAULT'].getint('MAIN_CLOCK_OVERTIME')
        PENALTY_CLOCK_MINOR = config['DEFAULT'].getint('PENALTY_CLOCK_MINOR')
        PENALTY_CLOCK_MAJOR = config['DEFAULT'].getint('PENALTY_CLOCK_MAJOR')
        PENALTY_CLOCK_MISCONDUCT = config['DEFAULT'].getint('PENALTY_CLOCK_MISCONDUCT')

        self.main_clock = MAIN_CLOCK_WARM_UP
        self.period = 1
        self.home_score = 0
        self.guest_score = 0
        self.horn = False
        self.auto_horn_sounded = True
        self.penalty_clocks_enabled = True
        self.home_penalty_clocks = []
        self.guest_penalty_clocks = []

    def change_period(self, delta):
        self.period += delta
        # Don't allow the period to go negative
        # Don't allow the period to go above the max allowed
        if self.period < 0:
            self.period = 0
        elif self.period > PERIOD_MAX:
            self.period = PERIOD_MAX

    def change_home_score(self, delta):
        self.home_score += delta
        # Don't allow the home score to go negative
        # Don't allow the home score to go above the max allowed
        if self.home_score < 0:
            self.home_score = 0
        elif self.home_score > SCORE_MAX:
            self.home_score = SCORE_MAX

    def change_guest_score(self, delta):
        self.guest_score += delta
        # Don't allow the guest score to go negative
        # Don't allow the guest score to go above the max allowed
        if self.guest_score < 0:
            self.guest_score = 0
        elif self.guest_score > SCORE_MAX:
            self.guest_score = SCORE_MAX

    def toggle_horn(self):
        self.horn = not self.horn

    def set_main_clock(self, seconds):
        self.main_clock = seconds
        # Don't allow the main clock to go negative
        # Don't allow the main clock to go above the max
        if self.main_clock < 0:
            self.main_clock = 0
        elif self.main_clock > MAIN_CLOCK_MAX:
            self.main_clock = MAIN_CLOCK_MAX
        self.auto_horn_sounded = False

    def set_penalty_clock(self, home, seconds):
        # Don't allow the penalty clock to go negative
        # Don't allow the penalty clock to go above the max
        if seconds > 0:
            if seconds > PENALTY_CLOCK_MAX:
                seconds = PENALTY_CLOCK_MAX
            if home:
                self.home_penalty_clocks.append(seconds)
            else:
                self.guest_penalty_clocks.append(seconds)

    def clear_penalty_clock(self, home, number):
        if home:
            if len(self.home_penalty_clocks) >= number:
                self.home_penalty_clocks.pop(number - 1)
        else:
            if len(self.guest_penalty_clocks) >= number:
                self.guest_penalty_clocks.pop(number - 1)

    def toggle_penalty_clocks_enabled(self):
        self.penalty_clocks_enabled = not self.penalty_clocks_enabled

    def update_clocks(self):
        if self.main_clock > 0:
            self.main_clock -= 1
        if self.penalty_clocks_enabled:
            for idx, seconds in enumerate(self.home_penalty_clocks):
                if seconds > 0:
                    self.home_penalty_clocks[idx] -= 1
            for idx, seconds in enumerate(self.guest_penalty_clocks):
                if seconds > 0:
                    self.guest_penalty_clocks[idx] -= 1
            # Remove clocks at 0
            for idx, seconds in enumerate(self.home_penalty_clocks):
                if seconds == 0:
                    self.home_penalty_clocks.pop(idx)
            for idx, seconds in enumerate(self.guest_penalty_clocks):
                if seconds == 0:
                    self.guest_penalty_clocks.pop(idx)
