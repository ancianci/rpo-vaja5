# Izracun enakomerne delitve stroskov

def split_expense(amount_cents, participant_ids):

    if type(amount_cents) is not int or amount_cents <= 0:
        raise ValueError("Neveljaven znesek stroska.")

    if not participant_ids:
        raise ValueError("Ni udelezencev.")

    if any(type(user_id) is not int or user_id <= 0
           for user_id in participant_ids):
        raise ValueError("Neveljaven ID udelezenca.")

    if len(participant_ids) != len(set(participant_ids)):
        raise ValueError("Udelezenci se ponavljajo.")

    participants = sorted(participant_ids)

    share, remainder = divmod(amount_cents, len(participants))

    shares = {}

    for index, user_id in enumerate(participants):
        shares[user_id] = share

        if index < remainder:
            shares[user_id] += 1

    return shares