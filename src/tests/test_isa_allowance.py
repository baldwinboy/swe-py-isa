import datetime as dt
from decimal import Decimal
from unittest import TestCase

from ..schema.isa_allowance import Account, AccountType, Client, Transaction
from ..service.isa_allowance import calculate_isa_allowance_for_account


class TestIsaAllowanceCalculatorStep1(TestCase):
    def test_simple_non_flexible_isa_allowance_calculator(self) -> None:
        client = Client(id=1)
        account = Account(
            id=1,
            account_type=AccountType.ISA,
            transactions=[
                Transaction(
                    amount=Decimal(5_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(10_000), transaction_date=dt.date(2024, 5, 10)
                ),
            ],
        )
        client.accounts.append(account)
        remaining = calculate_isa_allowance_for_account(
            client=client, account=account, tax_year=2024
        )
        assert remaining == Decimal(5_000)

    def test_simple_non_flexible_isa_allowance_calculator_with_withdrawal(self) -> None:
        client = Client(id=1)
        account = Account(
            id=1,
            account_type=AccountType.ISA,
            transactions=[
                Transaction(
                    amount=Decimal(5_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(10_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(-10_000), transaction_date=dt.date(2024, 6, 10)
                ),
            ],
        )
        client.accounts.append(account)
        remaining = calculate_isa_allowance_for_account(
            client=client, account=account, tax_year=2024
        )
        assert remaining == Decimal(5_000)


class TestIsaAllowanceCalculatorStep2(TestCase):
    def test_simple_flexible_isa_allowance_calculator_with_withdrawal(self) -> None:
        client = Client(id=1)
        account = Account(
            id=1,
            account_type=AccountType.Flexible_ISA,
            transactions=[
                Transaction(
                    amount=Decimal(5_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(10_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(-10_000), transaction_date=dt.date(2024, 6, 10)
                ),
            ],
        )
        client.accounts.append(account)
        remaining = calculate_isa_allowance_for_account(
            client=client, account=account, tax_year=2024
        )
        assert remaining == Decimal(15_000)


class TestIsaAllowanceCalculatorStep3(TestCase):
    def test_multiple_accounts_mixed_flexibility(self) -> None:
        client = Client(id=1)
        flex_account = Account(
            id=1,
            account_type=AccountType.Flexible_ISA,
            transactions=[
                Transaction(
                    amount=Decimal(4_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(5_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(-4_000), transaction_date=dt.date(2024, 6, 10)
                ),
            ],
        )
        non_flex_account = Account(
            id=2,
            account_type=AccountType.ISA,
            transactions=[
                Transaction(
                    amount=Decimal(10_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(4_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(-10_000), transaction_date=dt.date(2024, 6, 10)
                ),
                Transaction(
                    amount=Decimal(10_000), transaction_date=dt.date(2025, 6, 10)
                ),
            ],
        )
        client.accounts.extend([flex_account, non_flex_account])

        flex_remaining = calculate_isa_allowance_for_account(
            client=client, account=flex_account, tax_year=2024
        )
        assert flex_remaining == Decimal(1_000)

        non_flex_remaining = calculate_isa_allowance_for_account(
            client=client, account=non_flex_account, tax_year=2024
        )
        assert non_flex_remaining == Decimal(1_000)


class TestIsaAllowanceCalculatorStep4(TestCase):
    def test_simple_lisa_allowance_calculator(self) -> None:
        client = Client(id=1)
        account = Account(
            id=1,
            account_type=AccountType.Lifetime_ISA,
            transactions=[
                Transaction(
                    amount=Decimal(5_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(10_000), transaction_date=dt.date(2024, 5, 10)
                ),
            ],
        )
        client.accounts.append(account)
        remaining = calculate_isa_allowance_for_account(
            client=client, account=account, tax_year=2024
        )
        assert remaining == Decimal(0)

    def test_lisa_allowance_calculator_with_withdrawal(self) -> None:
        client = Client(id=1)
        account = Account(
            id=1,
            account_type=AccountType.Lifetime_ISA,
            transactions=[
                Transaction(
                    amount=Decimal(2_500), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(10_000), transaction_date=dt.date(2024, 5, 10)
                ),
                Transaction(
                    amount=Decimal(-10_000), transaction_date=dt.date(2024, 6, 10)
                ),
            ],
        )
        client.accounts.append(account)
        remaining = calculate_isa_allowance_for_account(
            client=client, account=account, tax_year=2024
        )
        assert remaining == Decimal(1_500)


class TestIsaAllowanceCalculatorStep5(TestCase):
    def test_combined_isa_and_lisa_with_large_isa_contributions(self) -> None:
        """
        Example Case - Showing how the contributions feed into each other.

        * The 20k ISA allowance is shared across the ISA and LISA account under a client
        * If we contribute more than 16k into an ISA, then the LISA annual limit is decreased by the contributions over 16k
           into the ISA
        * Example below:
            * 17k ISA contribution. Leaving 3k to contribute across the ISA and LISA.
            * The original 4k annual limit now is not valid, since a 4k contribution would take us over the total 20k figure.
            * Both accounts show 3k remaining.
        """
        client = Client(id=1)
        isa_account = Account(
            id=1,
            account_type=AccountType.ISA,
            transactions=[
                Transaction(
                    amount=Decimal(17_000), transaction_date=dt.date(2024, 5, 10)
                )
            ],
        )
        lisa_account = Account(
            id=2, account_type=AccountType.Lifetime_ISA, transactions=[]
        )
        client.accounts.extend([isa_account, lisa_account])

        lisa_remaining = calculate_isa_allowance_for_account(
            client=client, account=lisa_account, tax_year=2024
        )
        assert lisa_remaining == Decimal(3_000)

        isa_remaining = calculate_isa_allowance_for_account(
            client=client, account=isa_account, tax_year=2024
        )
        assert isa_remaining == Decimal(3_000)


class TestIsaAllowanceCalculatorStep6(TestCase):
    def test_adjust_isa_annual_allowance_from_inheritance(self) -> None:
        """
        Example Case - Adjusting the ISA annual allowance. This can happen for a few exception cases,
        the most common is inheriting an ISA - this effectively acts as additional permitted subscriptions to a
        tax year. In the industry this is known as an "APS Transfer".

        * APS Transfer into an ISA of 40k
        """
        client = Client(
            id=1,
            aps_transfers=[
                Transaction(
                    amount=Decimal(20_000), transaction_date=dt.date(2024, 4, 9)
                ),
                Transaction(
                    amount=Decimal(6_000), transaction_date=dt.date(2025, 4, 9)
                ),
            ],
        )
        isa_account = Account(
            id=1,
            account_type=AccountType.ISA,
            transactions=[
                Transaction(
                    amount=Decimal(17_000), transaction_date=dt.date(2024, 5, 10)
                )
            ],
        )
        lisa_account = Account(
            id=2, account_type=AccountType.Lifetime_ISA, transactions=[]
        )
        client.accounts.extend([isa_account, lisa_account])

        lisa_remaining = calculate_isa_allowance_for_account(
            client=client, account=lisa_account, tax_year=2024
        )
        assert lisa_remaining == Decimal(23_000)

        isa_remaining = calculate_isa_allowance_for_account(
            client=client, account=isa_account, tax_year=2024
        )
        assert isa_remaining == Decimal(23_000)
