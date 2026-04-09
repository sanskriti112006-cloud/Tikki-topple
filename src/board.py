from settings import TRACK_LENGTH

class Board:
    def __init__(self):
        self.track_length = TRACK_LENGTH

    def is_finished(self, tokens):
        return all(token.position >= self.track_length for token in tokens)

    def rank_tokens(self, tokens):
        return sorted(tokens, key=lambda t: t.position, reverse=True)

    def calculate_scores(self, players, tokens):
        ranked = self.rank_tokens(tokens)
        points_table = [12, 9, 7, 6, 5, 4, 3, 2, 1, 1, 1, 1]

        for p in players:
            p.score = 0

        for idx, token in enumerate(ranked):
            points = points_table[idx] if idx < len(points_table) else 1
            for p in players:
                if p.player_id == token.owner_id:
                    p.score += points

        return sorted(players, key=lambda p: p.score, reverse=True)