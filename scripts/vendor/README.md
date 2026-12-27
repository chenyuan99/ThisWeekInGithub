# Weekly requirements checker

`check_requirements.py` is a byte-for-byte copy from [chenyuan99/openspec-duvet-skill](https://github.com/chenyuan99/openspec-duvet-skill/blob/8d91799584ea847c46107ff2f5a0abec659eb6f9/skills/openspec-duvet/scripts/check_requirements.py).

- Commit `8d91799584ea847c46107ff2f5a0abec659eb6f9`
- SHA-256 `0df3a468f1e075312808f7dbf1f6ad50b5b7b804e840f4d2abb216cd4fff3bcf`

Upstream tested Duvet 0.4.2. This project exercises the same script with its pinned Duvet 0.4.3. The checker reads registered Markdown specs and standard OpenSpec headings. Review unusual formatting and compound sentences manually.

For an update, review the upstream diff, license and tests at an immutable commit. Download the raw file at that commit to a temporary path and verify `shasum -a 256` against the reviewed digest before replacing this copy unchanged. Update the permalink, commit and digest together. Rerun the [weekly checks](../../README.md#check-weekly-requirements) and investigate inventory changes separately.
