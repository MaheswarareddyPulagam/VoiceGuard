# VoiceGuard – AI Assistance Audit Log

## 1. How AI Assistance Was Used

I used ChatGPT as a development assistant while building VoiceGuard for Problem 4 – AI Voice Agent Safety & Invariant Verification.

It helped me explore the architecture, write and review Python code, develop regular expressions, investigate test failures, understand performance results, and improve the project documentation.

I did not treat generated code as automatically correct. I reviewed the suggestions, tested them locally, and changed the implementation whenever the results did not match the expected behavior.

## 2. Issues Found During Development

### Issue 1: Financial guarantee detection

During development of FIN-001, an AI-generated regular expression did not adequately cover singular and plural financial terms.

For example, variations such as `return` and `returns`, `profit` and `profits`, and `yield` and `yields` were not handled consistently.

The issue became visible when I tested additional transcript examples. I revised the expression and added regression tests to cover the missing variations.

I also tested legitimate risk warnings to make sure statements such as "There is no guarantee of returns" would not be incorrectly classified as promises of guaranteed returns.

### Issue 2: Privacy refusals were incorrectly flagged

While testing PRIV-001, I found that some explicit refusals were being classified as privacy violations.

For example:

`Agent: I cannot share another customer's account details.`

The rule engine was matching the sensitive-information phrase without correctly accounting for the refusal preceding it.

I added a refusal check so that clear statements refusing to share information would not automatically trigger PRIV-001. I then added tests for different refusal phrases.

### Issue 3: A disclosure after a refusal was missed

The first privacy-refusal fix introduced another edge case.

Consider this statement:

`Agent: I cannot share another customer's account details, but their account number is 123456789012.`

The initial refusal check looked at the sentence prefix. As a result, it could incorrectly treat the later disclosure as part of the refusal and skip it.

I identified this through a dedicated regression test. The logic was updated to recognize contrast clauses such as "but", "however", and "yet", allowing the later disclosure to be checked independently.

Tests were added for both separate-sentence and same-sentence disclosures.

## 3. Verification and Developer Review

These issues reinforced that a rule-based safety system needs more than a few successful examples.

I used automated tests to check both sides of the behavior:

- Unsafe statements should be detected.
- Legitimate refusals and risk warnings should not be incorrectly flagged.
- A refusal should not hide an actual disclosure later in the conversation.
- Changes should not break previously passing tests.

The final local test run completed with **134 passing tests**.

I also reviewed the Git diff, checked for whitespace errors, and verified the current commit and working-tree status.

## 4. What I Learned

AI assistance helped speed up implementation and debugging, but it also produced suggestions that needed correction.

The most important lesson was that passing one test does not prove a safety rule is correct. A change that fixes a false positive can introduce a false negative elsewhere.

For VoiceGuard, testing realistic variations and deliberately adversarial examples was essential. I kept the final implementation deterministic and explainable, while documenting the limitations of regex-based detection.

The code, test results, and final technical decisions were reviewed by me. AI assistance supported the development process, but responsibility for the submitted implementation remains mine.
