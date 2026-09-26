from decimal import Decimal

from ..schema.isa_allowance import Account, AccountType, Client
from .constants import ISA_ANNUAL_ALLOWANCE, LISA_ANNUAL_ALLOWANCE
from .dateutils import get_tax_year_from_date


def calculate_aps_transfer_allowance_for_client(
    client: Client,
    tax_year: int = 2024,
):
    """
    Calculate the APS transfer allowance for a client in a given tax year
    """
    return sum(
        [
            transfer.amount
            for transfer in client.aps_transfers
            if get_tax_year_from_date(transfer.transaction_date) == tax_year
        ]
    )


def calculate_isa_allowance_for_single_account(
    account: Account,
    tax_year: int = 2024,
    allowance: int | None = None,
    aps_transfer: int | None = None,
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
        # Top up with APS transfer, if any
        if aps_transfer:
            allowance += aps_transfer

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

    return max(allowance, 0)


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
    client_accounts = client.accounts
    client_account_indices = [
        i for i, e in enumerate(client_accounts) if e.id == account.id
    ]
    if not len(client_account_indices):
        raise ValueError("Account must belong to client")
    client_account_index = client_account_indices.pop()
    client_account = client_accounts[client_account_index]

    # Calculate APS transfer
    aps_transfer = None
    if len(client.aps_transfers):
        aps_transfer = calculate_aps_transfer_allowance_for_client(client, tax_year)

    # If there are no other accounts, return ISA allowance for single account
    if len(client_accounts) == 1:
        return calculate_isa_allowance_for_single_account(
            client_account, tax_year, aps_transfer=aps_transfer
        )

    # If there are other accounts, then treat the allowance strictly as the default ISA allowance + APS transfers, if any
    allowance = ISA_ANNUAL_ALLOWANCE
    if aps_transfer:
        allowance += aps_transfer

    for acc in client_accounts:
        allowance = calculate_isa_allowance_for_single_account(acc, tax_year, allowance)
        if allowance == 0:
            break

    return allowance
