class ApprovedPaymentStrategy:
    def process(self):
        return "APPROVED", "payment_approved", "[PAYMENT] Pago aprobado"


class FailedPaymentStrategy:
    def process(self):
        return "FAILED", "payment_failed", "[PAYMENT] Pago fallido intencionalmente"


def get_payment_strategy(payment_success):
    if payment_success:
        return ApprovedPaymentStrategy()

    return FailedPaymentStrategy()