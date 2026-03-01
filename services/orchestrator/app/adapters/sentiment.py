from app.models.schemas import SentimentScore


class SentimentAnalyzer:
    NEGATIVE_CUES = {'pareshan', 'problem', 'nahi', 'nonsense', 'harass', 'stop', 'complaint'}
    POSITIVE_CUES = {'karunga', 'pay', 'samajh', 'theek', 'haan', 'done'}

    def score(self, text: str) -> SentimentScore:
        lowered = text.lower()
        neg_hits = sum(1 for token in self.NEGATIVE_CUES if token in lowered)
        pos_hits = sum(1 for token in self.POSITIVE_CUES if token in lowered)

        polarity = max(-1.0, min(1.0, (pos_hits - neg_hits) / 4.0))
        frustration = min(1.0, neg_hits / 3.0)
        cooperation = min(1.0, pos_hits / 3.0)
        urgency = 0.8 if any(x in lowered for x in ('today', 'kal', 'abhi')) else 0.3

        return SentimentScore(
            polarity=polarity,
            frustration=frustration,
            cooperation=cooperation,
            urgency=urgency,
        )
