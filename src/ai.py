import random

class SimpleAI:
    def choose_action(self, game):
        top_tokens = game.stack[:3]
        if not top_tokens:
            return None

        best_move = None
        best_score = -9999

        possible_actions = []

        # Move actions
        for count in [1, 2, 3]:
            if len(game.stack) >= count:
                possible_actions.append(("move", count))

        # Reorder actions
        if len(game.stack) >= 2:
            possible_actions.append(("reorder", 2))
        if len(game.stack) >= 3:
            possible_actions.append(("reorder", 3))

        if game.can_use_power():
            possible_actions.append(("power", None))

        for action in possible_actions:
            score = self.evaluate_action(game, action)
            if score > best_score:
                best_score = score
                best_move = action

        return best_move

    def evaluate_action(self, game, action):
        action_type, value = action
        top_tokens = game.stack[:3]
        score = 0

        if action_type == "move":
            tokens = game.stack[:value]
            for t in tokens:
                if t.owner_id == game.current_player.player_id:
                    score += 12
                else:
                    score += 4
            score += random.randint(0, 4)

        elif action_type == "reorder":
            own = [t for t in top_tokens[:value] if t.owner_id == game.current_player.player_id]
            score += len(own) * 8
            score += random.randint(0, 5)

        elif action_type == "power":
            score += 10 + random.randint(0, 4)

        return score