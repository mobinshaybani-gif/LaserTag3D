
import random


class AIEngine:

    DIFFICULTIES = {
        "easy": 0.45,
        "normal": 0.70,
        "hard": 0.90,
        "expert": 1.0
    }

    def __init__(self, difficulty="normal"):
        self.difficulty = difficulty
        self.skill = self.DIFFICULTIES.get(difficulty, 0.70)

    # =================================
    # ابزارهای عمومی
    # =================================

    @staticmethod
    def _get(card, key, default=None):
        if isinstance(card, dict):
            return card.get(key, default)

        return getattr(card, key, default)

    @staticmethod
    def _field_info(field):
        if isinstance(field, dict):
            return field

        if hasattr(field, "get_info"):
            return field.get_info()

        if hasattr(field, "to_dict"):
            return field.to_dict()

        return {}

    def _card_id(self, card):
        return self._get(card, "card_id")

    def _card_type(self, card):
        return str(
            self._get(card, "card_type", "")
        ).lower()

    def _effect(self, card):
        effect_type = self._get(card, "effect_type", "")

        data = self._get(card, "effect_data", {})

        if not effect_type:
            return None, {}

        if not isinstance(data, dict):
            data = {}

        return effect_type, data

    def _harvest_value(self, field):

        if hasattr(field, "get_harvest_value"):
            try:
                return max(0, field.get_harvest_value())
            except Exception:
                pass

        info = self._field_info(field)

        table = info.get("harvest_table", {})

        count = info.get(
            "cards_count",
            len(info.get("cards", []))
        )

        values = []

        for key, value in table.items():
            try:
                if count >= int(key):
                    values.append(int(value))
            except (ValueError, TypeError):
                continue

        return max(values) if values else 0

    def _coins(self, player):
        return getattr(player, "coins", 0)

    def _cards_count(self, field):
        info = self._field_info(field)

        return info.get(
            "cards_count",
            len(info.get("cards", []))
        )

    def _is_frozen(self, field):
        return self._field_info(field).get(
            "is_frozen",
            False
        )

    # =================================
    # تحلیل زمین‌ها
    # =================================

    def analyze_fields(self, player):

        result = []

        for index, field in enumerate(
            getattr(player, "fields", [])
        ):

            info = self._field_info(field)

            product_id = info.get("product_id")

            if product_id is None:
                product_id = info.get("product")

            result.append({
                "index": index,
                "product_id": product_id,
                "cards_count": self._cards_count(field),
                "harvest_value": self._harvest_value(field),
                "frozen": self._is_frozen(field),
                "field": field
            })

        return result

    # =================================
    # ارزیابی کارت برای کاشت
    # =================================

    def _evaluate_card(self, player, card):

        if self._card_type(card) not in ("", "product"):
            return -100

        card_id = self._card_id(card)

        score = 0

        fields = self.analyze_fields(player)

        matching = [
            item for item in fields
            if item["product_id"] == card_id
        ]

        if matching:

            score += 30
            score += len(matching) * 5

            for item in matching:
                score += item["harvest_value"] * 4
                score += min(item["cards_count"], 5)

        else:

            empty_fields = [
                item for item in fields
                if item["product_id"] is None
                and not item["frozen"]
            ]

            if empty_fields:
                score += 12
            else:
                score -= 20

        return score + random.uniform(0, 0.5)

    def choose_card_to_plant(self, player):

        hand = getattr(player, "hand", [])

        candidates = []

        for index, card in enumerate(hand):

            score = self._evaluate_card(player, card)

            if score > -100:
                candidates.append((score, index))

        if not candidates:
            return None

        candidates.sort(reverse=True)

        if random.random() > self.skill:
            return random.choice(candidates)[1]

        return candidates[0][1]

    # =================================
    # انتخاب زمین مناسب
    # =================================

    def choose_field(self, player, card):

        card_id = self._card_id(card)

        fields = self.analyze_fields(player)

        candidates = []

        for item in fields:

            field = item["field"]

            if item["frozen"]:
                continue

            if hasattr(field, "can_plant"):

                try:
                    if not field.can_plant(card):
                        continue
                except Exception:
                    continue

            elif item["product_id"] not in (None, card_id):
                continue

            score = 0

            if item["product_id"] == card_id:

                score += 30
                score += item["harvest_value"] * 3
                score += item["cards_count"] * 2

            elif item["product_id"] is None:

                score += 15

            candidates.append((score, item["index"]))

        if not candidates:
            return None

        candidates.sort(reverse=True)

        if random.random() > self.skill:
            return random.choice(candidates)[1]

        return candidates[0][1]

    # =================================
    # تصمیم برداشت
    # =================================

    def should_harvest(self, field):

        if self._is_frozen(field):
            return False

        cards_count = self._cards_count(field)

        if cards_count <= 0:
            return False

        return self._harvest_value(field) > 0

    def choose_harvest(self, player):

        candidates = []

        for index, field in enumerate(
            getattr(player, "fields", [])
        ):

            if not self.should_harvest(field):
                continue

            value = self._harvest_value(field)

            candidates.append((value, index))

        if not candidates:
            return None

        candidates.sort(reverse=True)

        if random.random() > self.skill:
            return random.choice(candidates)[1]

        return candidates[0][1]

    # =================================
    # انتخاب کارت بازار
    # =================================

    def choose_market_card(self, player, market_cards):

        if not market_cards:
            return None

        candidates = []

        for index, card in enumerate(market_cards):

            if self._card_type(card) != "product":
                continue

            score = self._evaluate_card(player, card)

            if score > -100:
                candidates.append((score, index))

        if not candidates:
            return None

        candidates.sort(reverse=True)

        if random.random() > self.skill:
            return random.choice(candidates)[1]

        return candidates[0][1]

    # =================================
    # انتخاب کارت ویژه
    # =================================

    def _special_card_score(
        self,
        player,
        card,
        opponents,
        current_phase,
        max_fields=3
    ):

        effect_type, data = self._effect(card)

        if not effect_type:
            return -100, {}

        amount = data.get("amount", 1)

        if not isinstance(amount, (int, float)) or amount < 0:
            return -100, {}

        own_fields = self.analyze_fields(player)

        opponents = opponents or []

        score = -100
        target = {}

        # ---------------------------------
        # افزایش برداشت زمین خودی
        # ---------------------------------

        if effect_type == "increase_harvest":

            candidates = []

            for item in own_fields:

                if item["cards_count"] <= 0:
                    continue

                if item["frozen"]:
                    continue

                value = item["harvest_value"]

                candidate_score = (
                    30 + value * 5 + item["cards_count"] * 3
                )

                candidates.append(
                    (candidate_score, item["index"])
                )

            if candidates:

                candidates.sort(reverse=True)

                score, field_index = candidates[0]

                target["target_field_index"] = field_index

        # ---------------------------------
        # کاهش برداشت حریف‌ها
        # ---------------------------------

        elif effect_type == "decrease_harvest":

            opponent_value = 0
            affected = 0

            for opponent in opponents:

                for item in self.analyze_fields(opponent):

                    if item["cards_count"] > 0 and not item["frozen"]:

                        opponent_value += item["harvest_value"]
                        affected += 1

            if affected:

                score = 25 + opponent_value * 3 + affected * 4

        # ---------------------------------
        # یخ‌زدگی زمین حریف
        # ---------------------------------

        elif effect_type == "freeze_field":

            candidates = []

            for opponent in opponents:

                for item in self.analyze_fields(opponent):

                    if item["cards_count"] <= 0:
                        continue

                    if item["frozen"]:
                        continue

                    candidate_score = (
                        25
                        + item["harvest_value"] * 7
                        + item["cards_count"] * 3
                    )

                    candidates.append((
                        candidate_score,
                        opponent.player_id,
                        item["index"]
                    ))

            if candidates:

                candidates.sort(reverse=True)

                score, player_id, field_index = candidates[0]

                target["target_player_id"] = player_id
                target["target_field_index"] = field_index

        # ---------------------------------
        # ممنوعیت کاشت حریف
        # ---------------------------------

        elif effect_type == "block_planting":

            candidates = []

            for opponent in opponents:

                for item in self.analyze_fields(opponent):

                    if item["frozen"]:
                        continue

                    field = item["field"]

                    if hasattr(field, "has_effect"):
                        try:
                            if field.has_effect("block_planting"):
                                continue
                        except Exception:
                            pass

                    candidate_score = 30

                    if item["product_id"] is None:
                        candidate_score += 15

                    candidate_score += item["cards_count"] * 2

                    candidates.append((
                        candidate_score,
                        opponent.player_id,
                        item["index"]
                    ))

            if candidates:

                candidates.sort(reverse=True)

                score, player_id, field_index = candidates[0]

                target["target_player_id"] = player_id
                target["target_field_index"] = field_index

        # ---------------------------------
        # تراکتور
        # ---------------------------------

        elif effect_type == "extra_market_pick":

            if current_phase == "market":
                score = 45

        # ---------------------------------
        # جالیز سوم
        # ---------------------------------

        elif effect_type == "add_field":

            if len(player.fields) < max_fields:
                score = 35 + (max_fields - len(player.fields)) * 5

        # ---------------------------------
        # برداشت فوری
        # ---------------------------------

        elif effect_type == "instant_harvest":

            candidates = []

            for item in own_fields:

                if item["cards_count"] <= 0:
                    continue

                if item["frozen"]:
                    continue

                candidate_score = (
                    35
                    + item["harvest_value"] * 8
                    + item["cards_count"] * 2
                )

                candidates.append((
                    candidate_score,
                    item["index"]
                ))

            if candidates:

                candidates.sort(reverse=True)

                score, field_index = candidates[0]

                target["target_field_index"] = field_index

        # ---------------------------------
        # کارت اضافه از دسته
        # ---------------------------------

        elif effect_type == "extra_market_card":

            score = 38

        # ---------------------------------
        # بازگرداندن کارت ضعیف
        # ---------------------------------

        elif effect_type == "return_card":

            candidates = []

            for index, hand_card in enumerate(player.hand):

                if hand_card is card:
                    continue

                if self._effect(hand_card)[0]:
                    card_score = -10
                else:
                    card_score = self._evaluate_card(
                        player,
                        hand_card
                    )

                candidates.append((card_score, index))

            if candidates:

                candidates.sort()

                lowest_score, hand_index = candidates[0]

                score = 20 - lowest_score

                target["hand_card_index"] = hand_index

        # ---------------------------------
        # جایزه پایان بازی
        # ---------------------------------

        elif effect_type == "end_game_bonus":

            coins = data.get("coins", 3)

            if isinstance(coins, (int, float)) and coins > 0:
                score = 40 + coins * 5

        return score, target

    def choose_special_action(
        self,
        player,
        opponents=None,
        current_phase="plant",
        max_fields=3
    ):

        candidates = []

        for index, card in enumerate(player.hand):

            score, target = self._special_card_score(
                player,
                card,
                opponents,
                current_phase,
                max_fields
            )

            if score <= 0:
                continue

            candidates.append({
                "action": "special",
                "card_index": index,
                "score": score,
                "target_player_id": target.get(
                    "target_player_id"
                ),
                "target_field_index": target.get(
                    "target_field_index"
                ),
                "hand_card_index": target.get(
                    "hand_card_index"
                )
            })

        if not candidates:
            return None

        candidates.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        if random.random() > self.skill:
            return random.choice(candidates)

        return candidates[0]

    # =================================
    # ارزیابی معامله
    # =================================

    def evaluate_trade(self, offered, requested):

        if not isinstance(offered, dict):
            return False

        if not isinstance(requested, dict):
            return False

        offered_value = offered.get("value", 0)
        requested_value = requested.get("value", 0)

        if not isinstance(offered_value, (int, float)):
            return False

        if not isinstance(requested_value, (int, float)):
            return False

        if offered_value < 0 or requested_value < 0:
            return False

        if requested_value == 0:
            return True

        return offered_value >= requested_value * self.skill

    def choose_trade(self, offers):

        valid = []

        for offer in offers or []:

            if not isinstance(offer, dict):
                continue

            if self.evaluate_trade(
                offer.get("offered", {}),
                offer.get("requested", {})
            ):

                value = offer.get(
                    "offered", {}
                ).get("value", 0)

                valid.append((value, offer))

        if not valid:
            return None

        valid.sort(
            key=lambda item: item[0],
            reverse=True
        )

        if random.random() > self.skill:
            return random.choice(valid)[1]

        return valid[0][1]

    # =================================
    # تحلیل وضعیت بازیکن
    # =================================

    def evaluate_position(self, player):

        fields = self.analyze_fields(player)

        return {
            "coins": self._coins(player),
            "field_count": len(fields),
            "empty_fields": sum(
                1 for item in fields
                if item["product_id"] is None
            ),
            "ready_fields": sum(
                1 for item in fields
                if item["harvest_value"] > 0
            ),
            "hand_size": len(
                getattr(player, "hand", [])
            ),
            "special_cards": sum(
                1 for card in player.hand
                if self._effect(card)[0]
            )
        }

    # =================================
    # تصمیم اصلی
    # =================================

    def choose_action(self, player):

        harvest_index = self.choose_harvest(player)

        if harvest_index is not None:

            return {
                "action": "harvest",
                "field_index": harvest_index
            }

        card_index = self.choose_card_to_plant(player)

        if card_index is None:
            return {"action": "wait"}

        card = player.hand[card_index]

        field_index = self.choose_field(player, card)

        if field_index is None:
            return {"action": "wait"}

        return {
            "action": "plant",
            "card_index": card_index,
            "field_index": field_index
        }


if __name__ == "__main__":

    from players import Player
    from cards import Card

    ai = AIEngine("expert")

    player = Player(
        player_id=1,
        name="هوش مصنوعی آزمایشی",
        is_human=False
    )

    opponent = Player(
        player_id=2,
        name="حریف آزمایشی",
        is_human=False
    )

    player.initialize_fields(2)
    opponent.initialize_fields(2)

    product_card = Card(
        card_id="TEST_001",
        name="محصول آزمایشی",
        card_type="product",
        description="کارت آزمایشی",
        harvest_table={
            2: 1,
            3: 2,
            4: 3
        }
    )

    special_card = Card(
        card_id="TEST_SPECIAL",
        name="برداشت فوری",
        card_type="special",
        description="برداشت فوری",
        effect_type="instant_harvest",
        effect_data={}
    )

    player.hand.append(product_card)
    player.hand.append(special_card)

    print("=" * 45)
    print("JALIZ AI - ADVANCED AI TEST")
    print("=" * 45)

    print("تحلیل وضعیت:", ai.evaluate_position(player))

    print(
        "تصمیم کارت ویژه:",
        ai.choose_special_action(
            player,
            [opponent],
            "plant"
        )
    )

    print("تصمیم کاشت:", ai.choose_action(player))

    print("آزمایش پایان یافت.")
