# Engineering @ Fundment – Take Home Assessment

This is a take-home exercise for a backend developer role at Fundment. You'll be building a stateless calculator that works out the remaining ISA allowance for a client account - something grounded in rules we deal with daily.

The task has six steps, each building on the last. Please don't spend more than **3 hours** on it. Submit your work as a PR - we'll be looking at clean code, solid test coverage including edge cases, and structure that holds up when the rules change (and they will). If you've made assumptions, note them in the PR description.

**While we use LLM and AI tools as part of our day-to-day work, we ask that you strictly avoid using them during this assessment. We want to see how you think and write code.**

---

## Getting started

- We use [uv](https://docs.astral.sh/uv/) — run `uv sync` to install dependencies, then `uv run pytest` to run the tests
- Data models are in `src/schema/isa_allowance.py`
- Your implementation goes in `src/service/isa_allowance.py`
- The entry point is `calculate_isa_allowance_for_account()` — it returns a `Decimal` representing the remaining allowance
- Reference tests in `src/tests/` cover Steps 1 and 5 — add your own as you go

---

## Steps

### Step 1 - Non-Flexible ISA

The simplest case. A client has one ISA and has made some contributions during the tax year. Work out how much allowance they have left.

- Annual limit is £20,000 for the 2024/25 tax year
- Withdrawals don't restore allowance — once it's used, it's gone

### Step 2 - Flexible ISA

Same setup, but the ISA is flexible. The rule change is: withdrawals restore allowance, so the client can re-contribute what they've taken out.

How you model the difference between flexible and non-flexible behaviour is your call — that's part of what we're looking at.

### Step 3 - Multiple accounts, mixed flexibility

A client holds two ISAs: a flexible Cash ISA and a non-flexible Stocks & Shares ISA. The £20,000 limit is shared across both.

- Withdrawals from the flexible account restore allowance, but only for that account
- Withdrawals from the non-flexible account don't restore anything
- Contributions across both accounts can't exceed £20,000 combined in the tax year

### Step 4 - Lifetime ISA

Introduce a Lifetime ISA. LISAs are always flexible, with a separate annual limit of £4,000.

### Step 5 - ISA + Lifetime ISA combined

A client has both a regular ISA and a LISA. The LISA's contributions count towards the overall £20,000 limit, so the two accounts aren't independent.

For example: £4,000 into the LISA leaves £16,000 for the regular ISA.

### Step 6 - Custom limits *(optional)*

Some clients have a higher allowance than the standard £20,000 — most commonly from inheriting an ISA (known in the industry as an APS transfer). Add support for this.
