from decimal import Decimal

from ..schema.isa_allowance import Account, AccountType, Client
from .constants import ISA_ANNUAL_ALLOWANCE, LISA_ANNUAL_ALLOWANCE
from .dateutils import get_tax_year_from_date


def calculate_isa_allowance_for_single_account(
    account: Account, tax_year: int = 2024, allowance: int | None = None
):
    """
    Calculate the remaining ISA allowance for a given account,
    isolated from other accounts.
    """
    # Get the default allowance for the account type
    if not allowance:
        if (
            account.account_type == AccountType.ISA
            or account.account_type == AccountType.Flexible_ISA
        ):
            allowance = ISA_ANNUAL_ALLOWANCE
        elif account.account_type == AccountType.Lifetime_ISA:
            allowance = LISA_ANNUAL_ALLOWANCE
        else:
            raise ValueError(
                f"Invalid account type, must be one of: {', '.join([account_type.name for account_type in AccountType])}"
            )

    # Loop through transactions
    for transaction in account.transactions:
        # Skip transactions outside the given tax year
        if get_tax_year_from_date(transaction.transaction_date) != tax_year:
            continue
        # Skip withdrawals if account type is not flexible
        # Only `AccountType.ISA` is not flexible
        if transaction.amount < 0 and account.account_type == AccountType.ISA:
            continue
        allowance -= transaction.amount

    return allowance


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
    # Find the account matching the account passed through
    client_accounts = client.accounts.copy()
    client_account_indices = [
        i for i, e in enumerate(client_accounts) if e.id == account.id
    ]
    if not len(client_account_indices):
        raise ValueError("Account must belong to client")
    client_account_index = client_account_indices.pop()
    client_account = client_accounts.pop(client_account_index)

    # If there are no other accounts, return ISA allowance for single account
    if len(client_accounts) == 0:
        return calculate_isa_allowance_for_single_account(client_account, tax_year)

    # If there are other accounts, then treat the allowance strictly as the default ISA allowance
    allowance = calculate_isa_allowance_for_single_account(
        client_account, tax_year, ISA_ANNUAL_ALLOWANCE
    )
    for acc in client_accounts:
        allowance = calculate_isa_allowance_for_single_account(acc, tax_year, allowance)

    return allowance
