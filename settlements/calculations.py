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

# Izracun skupnega placanega zneska za posameznika

def calculate_paid(participant_ids, expenses):

    if not participant_ids:
        raise ValueError("Ni udelezencev.")

    if any(type(user_id) is not int or user_id <= 0
           for user_id in participant_ids):
        raise ValueError("Neveljaven ID udelezenca.")

    if len(participant_ids) != len(set(participant_ids)):
        raise ValueError("Udelezenci se ponavljajo.")

    paid = {user_id: 0 for user_id in participant_ids}

    for payer_id, amount_cents in expenses:

        if type(payer_id) is not int or payer_id not in paid:
            raise ValueError("Placnik ni udelezenec dogodka.")

        if type(amount_cents) is not int or amount_cents <= 0:
            raise ValueError("Neveljaven znesek stroska.")

        paid[payer_id] += amount_cents

    return paid

# Izracun osebnega financnega stanja

def calculate_balances(participant_ids, expenses):

    participant_ids = list(participant_ids)
    expenses = list(expenses)

    paid = calculate_paid(participant_ids, expenses)

    total_shares = {
        user_id: 0 for user_id in participant_ids
    }

    for payer_id, amount_cents in expenses:

        shares = split_expense(
            amount_cents, participant_ids
        )

        for user_id, share in shares.items():
            total_shares[user_id] += share

    balances = {}

    for user_id in participant_ids:

        balances[user_id] = {
            "paid_cents": paid[user_id],
            "share_cents": total_shares[user_id],
            "balance_cents": paid[user_id] - total_shares[user_id]
        }

    return balances

# Izracun medsebojnih dolgov

def calculate_debts(balances):

    amounts = {
        user_id: data["balance_cents"]
        for user_id, data in balances.items()
    }

    if any(type(amount) is not int for amount in amounts.values()):
        raise ValueError("Saldo mora biti izrazen v centih.")

    if sum(amounts.values()) != 0:
        raise ValueError("Vsota saldov mora biti 0.")

    debtors = []
    creditors = []

    for user_id, balance in sorted(amounts.items()):

        if balance < 0:
            debtors.append([user_id, -balance])

        elif balance > 0:
            creditors.append([user_id, balance])

    debts = []

    i = 0
    j = 0

    while i < len(debtors) and j < len(creditors):

        debtor_id, debt = debtors[i]
        creditor_id, credit = creditors[j]

        amount = min(debt, credit)

        debts.append({
            "debtor_id": debtor_id,
            "creditor_id": creditor_id,
            "amount_cents": amount
        })

        debtors[i][1] -= amount
        creditors[j][1] -= amount

        if debtors[i][1] == 0:
            i += 1

        if creditors[j][1] == 0:
            j += 1

    return debts