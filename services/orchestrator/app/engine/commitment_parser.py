from datetime import datetime, timedelta
import re

from app.models.schemas import PaymentCommitment


class CommitmentParser:
    AMOUNT_PATTERN = re.compile(r'(?:rs\.?|inr)?\s*([0-9]{2,7})', re.IGNORECASE)

    def parse(self, text: str) -> PaymentCommitment | None:
        amount_match = self.AMOUNT_PATTERN.search(text)
        if not amount_match:
            return None

        amount = float(amount_match.group(1))
        due_at = datetime.utcnow().replace(hour=18, minute=0, second=0, microsecond=0)

        if 'tomorrow' in text.lower() or 'kal' in text.lower():
            due_at = due_at + timedelta(days=1)

        channel = 'upi' if 'upi' in text.lower() else 'bank_transfer'

        return PaymentCommitment(amount=amount, due_at=due_at, payment_channel=channel, confidence=0.74)
