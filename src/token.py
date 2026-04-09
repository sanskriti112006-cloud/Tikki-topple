class Token:
    def __init__(self, token_id, owner_id, color):
        self.token_id = token_id
        self.owner_id = owner_id
        self.color = color
        self.position = 0

    def move_forward(self, steps=1, max_pos=12):
        self.position = min(self.position + steps, max_pos)

    def __repr__(self):
        return f"T{self.owner_id}-{self.token_id}(P{self.position})"