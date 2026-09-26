from decimal import Decimal

from ..schema.isa_allowance import Account, AccountType, Client
from .constants import ISA_ANNUAL_ALLOWANCE, LISA_ANNUAL_ALLOWANCE
from .dateutils import get_tax_year_from_date


def calculate_isa_allowance_for_account(
    client: Client,
    account: Account,
    tax_year: int = 2024,
) -> Decimal:
    """
    Main entrypoint for calculating the remaining ISA allowance for a given account.

    Points to note:
    * The client object contains all accounts and their transactions.
    * Contributions from other ISA accounts under a client can influence the remaining allowance.
    """
    # Get the default allowance for the account type
    if account.account_type == AccountType.ISA:
        allowance = ISA_ANNUAL_ALLOWANCE
    elif account.account_type == AccountType.Lifetime_ISA:
        allowance = LISA_ANNUAL_ALLOWANCE
    else:
        raise ValueError("Invalid account type, must be one of: ISA, Lifetime ISA")

    # Loop through transactions
    for transaction in account.transactions:
        # Skip transactions outside the given tax year
        if get_tax_year_from_date(transaction.transaction_date) != tax_year:
            continue
        # Skip withdrawals as these do not restore allowance
        if transaction.amount < 0:
            continue
        allowance -= transaction.amount

    return allowance