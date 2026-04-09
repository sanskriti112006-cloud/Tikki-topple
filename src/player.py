class Player:
    def __init__(self, player_id, name, color, is_ai=False):
        self.player_id = player_id
        self.name = name
        self.color = color
        self.is_ai = is_ai
        self.tokens = []
        self.score = 0
        self.power_used = False

    def add_token(self, token):
        self.tokens.append(token)

    def __repr__(self):
        return f"{self.name} ({'AI' if self.is_ai else 'Human'})"