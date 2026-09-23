from decimal import Decimal

from ..schema.isa_allowance import Account, Client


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
    raise NotImplementedError
