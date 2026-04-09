import random

POWER_TYPES = [
    "double_step",
    "shield",
    "shuffle_top",
]

class PowerManager:
    def __init__(self):
        self.player_powers = {}

    def assign_random_power(self, player_id):
        if player_id not in self.player_powers:
            self.player_powers[player_id] = random.choice(POWER_TYPES)

    def get_power(self, player_id):
        return self.player_powers.get(player_id, None)

    def consume_power(self, player_id):
        if player_id in self.player_powers:
            del self.player_powers[player_id]