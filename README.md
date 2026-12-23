# FactoryOS Agent QA

An agent reports that CI passed. Did the required GitHub Actions jobs pass on the exact commit under review? This Python 3.10+ CLI checks a GitHub Checks API response locally. It uses only the standard library.

## Try it offline

Run from the repository root.

```sh
python3 -m unittest -v
python3 agent_qa.py --head aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --require unit < examples/checks.json
```

Change one character of the SHA to see `wrong_commit`. Add `--require lint` to see a missing job.

## Check a real pull request

Use an authenticated GitHub CLI with read access to the PR and checks. Set the repository, PR number and expected job names yourself. Run the verifier from a trusted checkout.

```bash
set -euo pipefail
repo=OWNER/REPO
pr=42
head=$(gh api "repos/$repo/pulls/$pr" --jq .head.sha)
gh api "repos/$repo/commits/$head/check-runs?filter=latest&per_page=100" |
  python3 agent_qa.py --head "$head" --require unit --require lint
test "$head" = "$(gh api "repos/$repo/pulls/$pr" --jq .head.sha)"
```

Exit 0 means all required jobs passed. Exit 1 means at least one job lacks qualifying evidence. Exit 2 means malformed input or incomplete pagination. A snapshot must contain all check runs in a single response. Duplicate job names are ambiguous. Give jobs unique names across workflows.

## Trust boundaries

Keep the policy, expected SHA and API data outside the agent's control. A fabricated JSON file can pass. The app slug identifies GitHub Actions within trusted API data. It cannot establish which workflow produced a job or whether its tests were meaningful. Review workflow changes independently and enforce branch protection.

The tool evaluates one snapshot. It cannot predict later reruns or commits. Checks attached only to a synthetic merge commit do not qualify for a PR head. Deployment, human approval and repository writes are outside its scope.

## Contributing

Include a minimal synthetic fixture and regression test for each new case. Avoid real workflow logs, credentials and private repository data.

MIT licensed. See LICENSE.
